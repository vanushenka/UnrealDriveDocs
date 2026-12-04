#include "DocsCaptureSubsystem.h"

#include "AssetCompilingManager.h"
#include "Editor.h"
#include "Editor/EditorPerformanceSettings.h"
#include "EditorModeManager.h"
#include "EditorViewportClient.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "Framework/Docking/TabManager.h"
#include "GenericPlatform/GenericApplication.h"
#include "GenericPlatform/ICursor.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HitProxies.h"
#include "IAssetViewport.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphNode.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "EdGraphSchema_K2.h"
#include "EdGraphSchema_K2_Actions.h"
#include "K2Node_Knot.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "Input/Events.h"
#include "Layout/Children.h"
#include "Layout/WidgetPath.h"
#include "LevelEditor.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "SceneView.h"
#include "UnrealClient.h"
#include "UnrealWidget.h"
#include "Widgets/Docking/SDockTab.h"
#include "Widgets/SViewport.h"
#include "Widgets/SWindow.h"
#include "Widgets/Text/STextBlock.h"

DEFINE_LOG_CATEGORY_STATIC(LogDocsCapture, Log, All);

namespace DocsCaptureImpl
{
	/** Slate's back buffer alpha is not coverage; a capture is opaque as the screen shows it. */
	constexpr uint8 OpaqueAlpha = 255;

	/** Bits of the button mask GetPointerState reports. */
	constexpr int32 LeftButtonBit = 1 << 0;
	constexpr int32 RightButtonBit = 1 << 1;
	constexpr int32 MiddleButtonBit = 1 << 2;

	/** The faux cursor holds whole pixels; an injected position between them is still where the storyboard left it. */
	constexpr double CursorPositionTolerance = 1.0;

	const FName DockTabType(TEXT("SDockTab"));
	const FName TextBlockType(TEXT("STextBlock"));

	/** The name of the session's realtime override on the level viewport (the viewport's toolbar shows it). */
	FText RealtimeOverrideName() { return NSLOCTEXT("DocsCapture", "RealtimeOverride", "Docs Capture"); }

	FKey ToKey(EDocsCaptureButton Button)
	{
		switch (Button)
		{
		case EDocsCaptureButton::Right: return EKeys::RightMouseButton;
		case EDocsCaptureButton::Middle: return EKeys::MiddleMouseButton;
		default: return EKeys::LeftMouseButton;
		}
	}

	FModifierKeysState MakeModifiers(const TSet<FKey>& HeldKeys)
	{
		return FModifierKeysState(
			HeldKeys.Contains(EKeys::LeftShift), HeldKeys.Contains(EKeys::RightShift),
			HeldKeys.Contains(EKeys::LeftControl), HeldKeys.Contains(EKeys::RightControl),
			HeldKeys.Contains(EKeys::LeftAlt), HeldKeys.Contains(EKeys::RightAlt),
			HeldKeys.Contains(EKeys::LeftCommand), HeldKeys.Contains(EKeys::RightCommand),
			/*bInAreCapsLocked*/ false);
	}

	/** A window a capture of the main window shows over it: a menu or a normal window, not a tooltip or a drag decorator. */
	bool IsPastedOverMainWindow(const SWindow& Window)
	{
		return Window.GetType() == EWindowType::Menu || Window.GetType() == EWindowType::Normal;
	}

	uint32 MouseUser() { return static_cast<uint32>(FSlateApplication::Get().GetUserIndexForMouse()); }
	uint32 KeyboardUser() { return static_cast<uint32>(FSlateApplication::Get().GetUserIndexForKeyboard()); }
}

/**
 * Swallows the real mouse while a session runs, so a pointer passing over the editor window cannot disturb a
 * storyboard. An injection scope lets exactly one event of the session pass: the first the blocker sees takes the pass.
 * An event whose handler opens a modal window (a dialog) runs the window's whole loop inside it; the real mouse stays
 * blocked there, and the session's own events inside the loop open scopes of their own. Keyboard events pass: the OS
 * sends them only to the foreground window, and the console must stay usable (DocsCapture.EndSession).
 */
class FDocsCaptureInputBlocker : public IInputProcessor
{
public:
	explicit FDocsCaptureInputBlocker(UDocsCaptureSubsystem* InOwner) : Owner(InOwner) {}

	virtual void Tick(const float DeltaTime, FSlateApplication& SlateApp, TSharedRef<ICursor> Cursor) override
	{
		if (UDocsCaptureSubsystem* Subsystem = Owner.Get())
		{
			Subsystem->ReassertSessionState();
			Subsystem->DispatchQueuedButtons();
		}
	}

	virtual bool HandleMouseMoveEvent(FSlateApplication&, const FPointerEvent&) override { return !TakePass(); }
	virtual bool HandleMouseButtonDownEvent(FSlateApplication&, const FPointerEvent&) override { return !TakePass(); }
	virtual bool HandleMouseButtonUpEvent(FSlateApplication&, const FPointerEvent&) override { return !TakePass(); }
	virtual bool HandleMouseButtonDoubleClickEvent(FSlateApplication&, const FPointerEvent&) override { return !TakePass(); }
	virtual bool HandleMouseWheelOrGestureEvent(FSlateApplication&, const FPointerEvent&, const FPointerEvent*) override { return !TakePass(); }
	virtual const TCHAR* GetDebugName() const override { return TEXT("DocsCaptureInputBlocker"); }

	/** Set by an injection scope: the next mouse event the blocker sees is the session's own. */
	bool bPassNext = false;

private:
	bool TakePass()
	{
		const bool bPass = bPassNext;
		bPassNext = false;
		return bPass;
	}

	TWeakObjectPtr<UDocsCaptureSubsystem> Owner;
};

namespace DocsCaptureImpl
{
	/** Lets the one event sent inside its scope pass the blocker as the session's own. */
	struct FInjectionScope
	{
		explicit FInjectionScope(FDocsCaptureInputBlocker& InBlocker) : Blocker(InBlocker)
		{
			checkf(!Blocker.bPassNext, TEXT("DocsCapture: an injected event never reached the input blocker"));
			Blocker.bPassNext = true;
		}
		~FInjectionScope() { Blocker.bPassNext = false; }
		FDocsCaptureInputBlocker& Blocker;
	};
}

static FAutoConsoleCommand GDocsCaptureEndSessionCommand(
	TEXT("DocsCapture.EndSession"),
	TEXT("Ends a docs capture session: releases held input and gives the real mouse back to the editor."),
	FConsoleCommandDelegate::CreateLambda([]()
	{
		if (GEditor)
		{
			if (UDocsCaptureSubsystem* Subsystem = GEditor->GetEditorSubsystem<UDocsCaptureSubsystem>())
			{
				Subsystem->EndSession();
			}
		}
	}));

void UDocsCaptureSubsystem::Deinitialize()
{
	if (bSessionActive)
	{
		EndSession();
	}
	Super::Deinitialize();
}

bool UDocsCaptureSubsystem::BeginSession()
{
	if (bSessionActive)
	{
		UE_LOG(LogDocsCapture, Error, TEXT("BeginSession: a session is already active"));
		return false;
	}
	if (!ensureMsgf(FSlateApplication::IsInitialized() && GetRootWindow().IsValid(), TEXT("DocsCapture needs the level editor's main window")))
	{
		return false;
	}

	// A background editor stops rendering its viewports and throttles its tick; the change is not saved to config.
	UEditorPerformanceSettings* PerformanceSettings = GetMutableDefault<UEditorPerformanceSettings>();
	bSavedThrottleWhenNotForeground = PerformanceSettings->bThrottleCPUWhenNotForeground != 0;
	PerformanceSettings->bThrottleCPUWhenNotForeground = false;

	InputBlocker = MakeShared<FDocsCaptureInputBlocker>(this);
	FSlateApplication::Get().RegisterInputPreProcessor(InputBlocker, EInputPreProcessorType::Overlay);

	bSessionActive = true;
	bHasPointer = false;
	PressedButtons.Reset();
	HeldKeys.Reset();
	ReassertSessionState();
	return true;
}

void UDocsCaptureSubsystem::EndSession()
{
	if (!bSessionActive)
	{
		return;
	}
	if (!FSlateApplication::IsInitialized())
	{
		// Editor shutdown: Slate and its input are already gone.
		bSessionActive = false;
		return;
	}

	// Leave no drag or held key behind in the editor.
	for (const FKey& Button : PressedButtons.Array())
	{
		const EDocsCaptureButton Which = Button == EKeys::RightMouseButton ? EDocsCaptureButton::Right
			: Button == EKeys::MiddleMouseButton ? EDocsCaptureButton::Middle : EDocsCaptureButton::Left;
		PointerButton(LastWindowPixel, Which, false);
	}
	for (const FKey& Key : HeldKeys.Array())
	{
		KeyEvent(Key.GetFName(), false);
	}

	QueuedButtons.Reset();
	ReleaseViewportRealtime();
	if (const TSharedPtr<IAssetViewport> Hidden = GizmoHiddenViewport.Pin())
	{
		Hidden->GetAssetViewportClient().ShowWidget(true);
	}
	GizmoHiddenViewport = nullptr;
	if (const TSharedPtr<IAssetViewport> InGameView = GameViewViewport.Pin())
	{
		if (InGameView->IsInGameView())
		{
			InGameView->ToggleGameView();
		}
	}
	GameViewViewport = nullptr;
	if (const TSharedPtr<IAssetViewport> Decorated = DecorationsViewport.Pin())
	{
		FEditorViewportClient& Client = Decorated->GetAssetViewportClient();
		Client.EngineShowFlags.SetGrid(bDecorationsGridWas);
		Client.bDrawAxes = bDecorationsAxesWas;
		Client.Invalidate();
	}
	DecorationsViewport = nullptr;
	FSlateApplication& App = FSlateApplication::Get();
	App.UnregisterInputPreProcessor(InputBlocker);
	InputBlocker.Reset();
	App.UsePlatformCursorForCursorUser(true);
	GetMutableDefault<UEditorPerformanceSettings>()->bThrottleCPUWhenNotForeground = bSavedThrottleWhenNotForeground;
	bSessionActive = false;
}

void UDocsCaptureSubsystem::ReassertSessionState()
{
	if (!bSessionActive)
	{
		return;
	}
	FSlateApplication& App = FSlateApplication::Get();

	// Real mouse moves over the window hand the cursor user back the platform cursor; give it the faux one again
	// (a no-op when it still has it) and put it where the storyboard left it.
	App.UsePlatformCursorForCursorUser(false);
	if (bHasPointer && !FVector2D(App.GetCursorPos()).Equals(LastScreenPosition, DocsCaptureImpl::CursorPositionTolerance))
	{
		App.SetCursorPos(LastScreenPosition);
	}

	// A viewport takes mouse capture only while Slate believes the application is active.
	if (!App.IsActive())
	{
		App.OnApplicationActivationChanged(true);
	}

	HoldViewportRealtime();
}

void UDocsCaptureSubsystem::HoldViewportRealtime()
{
	// The level viewport appears some frames after the editor starts, and a layout change replaces it.
	const TSharedPtr<IAssetViewport> Viewport = GetLevelViewport();
	if (!Viewport.IsValid() || RealtimeViewport.Pin() == Viewport)
	{
		return;
	}
	ReleaseViewportRealtime();
	// A temporary override, not the saved realtime setting: frames are captured every tick, so the scene must redraw
	// every tick, whatever the user's viewport setting is.
	Viewport->GetAssetViewportClient().AddRealtimeOverride(true, DocsCaptureImpl::RealtimeOverrideName());
	RealtimeViewport = Viewport;
}

void UDocsCaptureSubsystem::ReleaseViewportRealtime()
{
	if (const TSharedPtr<IAssetViewport> Viewport = RealtimeViewport.Pin())
	{
		Viewport->GetAssetViewportClient().RemoveRealtimeOverride(DocsCaptureImpl::RealtimeOverrideName());
	}
	RealtimeViewport.Reset();
}

TSharedPtr<SWindow> UDocsCaptureSubsystem::GetRootWindow() const
{
	return FGlobalTabmanager::Get()->GetRootWindow();
}

TSharedPtr<IAssetViewport> UDocsCaptureSubsystem::GetLevelViewport() const
{
	FLevelEditorModule& LevelEditor = FModuleManager::LoadModuleChecked<FLevelEditorModule>(TEXT("LevelEditor"));
	return LevelEditor.GetFirstActiveViewport();
}

bool UDocsCaptureSubsystem::PrepareInjection(TSharedPtr<SWindow>& OutRoot)
{
	if (!bSessionActive)
	{
		UE_LOG(LogDocsCapture, Error, TEXT("Input needs an active session: call BeginSession first"));
		return false;
	}
	OutRoot = GetRootWindow();
	if (!ensureMsgf(OutRoot.IsValid(), TEXT("DocsCapture: the level editor's main window is gone")))
	{
		return false;
	}
	ReassertSessionState();
	return true;
}

void UDocsCaptureSubsystem::SetWindowSize(int32 Width, int32 Height)
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	if (!ensureMsgf(Root.IsValid(), TEXT("DocsCapture: no main window")))
	{
		return;
	}
	if (Root->IsWindowMaximized())
	{
		Root->Restore();
	}
	Root->ReshapeWindow(FVector2D(Root->GetPositionInScreen()), FVector2D(static_cast<double>(Width), static_cast<double>(Height)));
}

FIntPoint UDocsCaptureSubsystem::GetWindowSize() const
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	return Root.IsValid() ? FVector2D(Root->GetSizeInScreen()).IntPoint() : FIntPoint::ZeroValue;
}

float UDocsCaptureSubsystem::GetWindowDpiScale() const
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	return Root.IsValid() ? Root->GetDPIScaleFactor() : 0.f;
}

bool UDocsCaptureSubsystem::GetViewportRect(FIntPoint& OutMin, FIntPoint& OutSize) const
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	const TSharedPtr<IAssetViewport> Viewport = GetLevelViewport();
	const TSharedPtr<SViewport> Widget = Viewport.IsValid() ? Viewport->GetViewportWidget().Pin() : nullptr;
	if (!Root.IsValid() || !Widget.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("GetViewportRect: no active level viewport"));
		return false;
	}
	const FGeometry& Geometry = Widget->GetTickSpaceGeometry();
	OutMin = (FVector2D(Geometry.GetAbsolutePosition()) - FVector2D(Root->GetPositionInScreen())).IntPoint();
	OutSize = FVector2D(Geometry.GetAbsoluteSize()).IntPoint();
	return true;
}

bool UDocsCaptureSubsystem::WorldToWindowPixel(const FVector& WorldPosition, FVector2D& OutWindowPixel) const
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	const TSharedPtr<IAssetViewport> AssetViewport = GetLevelViewport();
	const TSharedPtr<SViewport> Widget = AssetViewport.IsValid() ? AssetViewport->GetViewportWidget().Pin() : nullptr;
	if (!Root.IsValid() || !Widget.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("WorldToWindowPixel: no active level viewport"));
		return false;
	}
	FEditorViewportClient& Client = AssetViewport->GetAssetViewportClient();
	FViewport* Viewport = Client.Viewport;
	if (!ensureMsgf(Viewport && Viewport->GetSizeXY().GetMin() > 0, TEXT("DocsCapture: the level viewport has no size")))
	{
		return false;
	}

	FSceneViewFamilyContext ViewFamily(FSceneViewFamily::ConstructionValues(Viewport, Client.GetScene(), Client.EngineShowFlags)
		.SetRealtimeUpdate(Client.IsRealtime()));
	const FSceneView* View = Client.CalcSceneView(&ViewFamily);
	if (View->WorldToScreen(WorldPosition).W <= 0.0)
	{
		return false; // Behind the camera.
	}
	FVector2D ViewportPixel;
	if (!View->WorldToPixel(WorldPosition, ViewportPixel))
	{
		return false;
	}

	// Viewport pixels -> the widget's local units (render resolution may differ from the widget) -> screen.
	const FGeometry& Geometry = Widget->GetTickSpaceGeometry();
	const FVector2D LocalSize(Geometry.GetLocalSize());
	const FVector2D Local = ViewportPixel * LocalSize / FVector2D(Viewport->GetSizeXY());
	OutWindowPixel = FVector2D(Geometry.LocalToAbsolute(Local)) - FVector2D(Root->GetPositionInScreen());
	return true;
}

bool UDocsCaptureSubsystem::PointerMove(const FVector2D& WindowPixel)
{
	TSharedPtr<SWindow> Root;
	if (!PrepareInjection(Root))
	{
		return false;
	}
	FSlateApplication& App = FSlateApplication::Get();
	const FVector2D Screen = FVector2D(Root->GetPositionInScreen()) + WindowPixel;
	const FVector2D Last = bHasPointer ? LastScreenPosition : Screen;

	// The faux cursor moves first, as the OS cursor does before it reports a move; the event's delta is what a
	// captured viewport turns into MouseX / MouseY.
	App.SetCursorPos(Screen);
	const FPointerEvent Event(DocsCaptureImpl::MouseUser(), FSlateApplication::CursorPointerIndex, Screen, Last,
		PressedButtons, EKeys::Invalid, 0.f, DocsCaptureImpl::MakeModifiers(HeldKeys));
	{
		DocsCaptureImpl::FInjectionScope Scope(*InputBlocker);
		App.ProcessMouseMoveEvent(Event);
	}
	// Windows follows a move the mouse is not captured for with WM_SETCURSOR, which asks Slate for a cursor query
	// (FWindowsApplication::ProcessDeferredMessage). The query is what lets a level viewport see the pixel under the
	// pointer (FEditorViewportClient::GetCursor) and pick the gizmo axis there; without it a press drags whatever axis
	// was under the last click.
	if (!App.HasAnyMouseCaptor())
	{
		App.OnCursorSet();
	}
	LastScreenPosition = Screen;
	LastWindowPixel = WindowPixel;
	bHasPointer = true;
	return true;
}

bool UDocsCaptureSubsystem::PointerButton(const FVector2D& WindowPixel, EDocsCaptureButton Button, bool bDown)
{
	const FKey Key = DocsCaptureImpl::ToKey(Button);
	if (PressedButtons.Contains(Key) == bDown)
	{
		UE_LOG(LogDocsCapture, Error, TEXT("PointerButton: %s is already %s"), *Key.ToString(), bDown ? TEXT("down") : TEXT("up"));
		return false;
	}
	if ((!bHasPointer || LastWindowPixel != WindowPixel) && !PointerMove(WindowPixel))
	{
		return false;
	}
	TSharedPtr<SWindow> Root;
	if (!PrepareInjection(Root))
	{
		return false;
	}

	// The event carries the buttons as they are after it, as Slate's own platform path builds it.
	TSet<FKey> After = PressedButtons;
	if (bDown)
	{
		After.Add(Key);
	}
	else
	{
		After.Remove(Key);
	}
	FSlateApplication& App = FSlateApplication::Get();
	const FPointerEvent Event(DocsCaptureImpl::MouseUser(), FSlateApplication::CursorPointerIndex, LastScreenPosition,
		LastScreenPosition, After, Key, 0.f, DocsCaptureImpl::MakeModifiers(HeldKeys));
	// Held as the event leaves them before it is sent, as Slate's own state is: a modal window the event opens runs its
	// loop inside the call, and the session's events in that loop must see the button released.
	PressedButtons = MoveTemp(After);
	{
		DocsCaptureImpl::FInjectionScope Scope(*InputBlocker);
		// No native window: the session never asks the OS to capture the real mouse for a button press.
		bDown ? App.ProcessMouseButtonDownEvent(nullptr, Event) : App.ProcessMouseButtonUpEvent(Event);
	}
	return true;
}

bool UDocsCaptureSubsystem::QueueButton(const FVector2D& WindowPixel, EDocsCaptureButton Button, bool bDown)
{
	if (!bSessionActive)
	{
		UE_LOG(LogDocsCapture, Error, TEXT("QueueButton needs an active session: call BeginSession first"));
		return false;
	}
	QueuedButtons.Add({WindowPixel, Button, bDown});
	return true;
}

void UDocsCaptureSubsystem::DispatchQueuedButtons()
{
	// Taken out first: a modal loop that one of them opens ticks the blocker again, inside this call.
	const TArray<FQueuedButton> Queued = MoveTemp(QueuedButtons);
	QueuedButtons.Reset();
	for (const FQueuedButton& Item : Queued)
	{
		if (!PointerButton(Item.WindowPixel, Item.Button, Item.bDown))
		{
			UE_LOG(LogDocsCapture, Error, TEXT("DispatchQueuedButtons: a queued %s %s at (%.0f, %.0f) failed"),
				*DocsCaptureImpl::ToKey(Item.Button).ToString(), Item.bDown ? TEXT("press") : TEXT("release"),
				Item.WindowPixel.X, Item.WindowPixel.Y);
		}
	}
}

bool UDocsCaptureSubsystem::PointerWheel(const FVector2D& WindowPixel, float Delta)
{
	if ((!bHasPointer || LastWindowPixel != WindowPixel) && !PointerMove(WindowPixel))
	{
		return false;
	}
	TSharedPtr<SWindow> Root;
	if (!PrepareInjection(Root))
	{
		return false;
	}
	FSlateApplication& App = FSlateApplication::Get();
	const FPointerEvent Event(DocsCaptureImpl::MouseUser(), FSlateApplication::CursorPointerIndex, LastScreenPosition,
		LastScreenPosition, PressedButtons, EKeys::Invalid, Delta, DocsCaptureImpl::MakeModifiers(HeldKeys));
	DocsCaptureImpl::FInjectionScope Scope(*InputBlocker);
	App.ProcessMouseWheelOrGestureEvent(Event, nullptr);
	return true;
}

bool UDocsCaptureSubsystem::KeyEvent(FName KeyName, bool bDown)
{
	const FKey Key(KeyName);
	if (!Key.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("KeyEvent: unknown key '%s'"), *KeyName.ToString());
		return false;
	}
	if (HeldKeys.Contains(Key) == bDown)
	{
		UE_LOG(LogDocsCapture, Error, TEXT("KeyEvent: %s is already %s"), *KeyName.ToString(), bDown ? TEXT("down") : TEXT("up"));
		return false;
	}
	TSharedPtr<SWindow> Root;
	if (!PrepareInjection(Root))
	{
		return false;
	}
	if (bDown)
	{
		HeldKeys.Add(Key);
	}
	else
	{
		HeldKeys.Remove(Key);
	}
	FSlateApplication& App = FSlateApplication::Get();
	const FKeyEvent Event(Key, DocsCaptureImpl::MakeModifiers(HeldKeys), DocsCaptureImpl::KeyboardUser(), /*bIsRepeat*/ false,
		/*CharacterCode*/ 0, /*KeyCode*/ 0);
	// The blocker lets keys pass: no injection scope.
	bDown ? App.ProcessKeyDownEvent(Event) : App.ProcessKeyUpEvent(Event);
	return true;
}

bool UDocsCaptureSubsystem::TypeText(const FString& Text)
{
	TSharedPtr<SWindow> Root;
	if (!PrepareInjection(Root))
	{
		return false;
	}
	FSlateApplication& App = FSlateApplication::Get();
	for (const TCHAR Character : Text)
	{
		const FCharacterEvent Event(Character, DocsCaptureImpl::MakeModifiers(HeldKeys), DocsCaptureImpl::KeyboardUser(), /*bIsRepeat*/ false);
		App.ProcessKeyCharEvent(Event);
	}
	return true;
}

bool UDocsCaptureSubsystem::FocusViewport()
{
	const TSharedPtr<IAssetViewport> Viewport = GetLevelViewport();
	const TSharedPtr<SViewport> Widget = Viewport.IsValid() ? Viewport->GetViewportWidget().Pin() : nullptr;
	if (!Widget.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("FocusViewport: no active level viewport"));
		return false;
	}
	FSlateApplication::Get().SetAllUserFocus(Widget, EFocusCause::Mouse);
	return true;
}

void UDocsCaptureSubsystem::GetPointerState(FVector2D& OutWindowPixel, int32& OutButtonMask) const
{
	OutWindowPixel = LastWindowPixel;
	OutButtonMask = (PressedButtons.Contains(EKeys::LeftMouseButton) ? DocsCaptureImpl::LeftButtonBit : 0)
		| (PressedButtons.Contains(EKeys::RightMouseButton) ? DocsCaptureImpl::RightButtonBit : 0)
		| (PressedButtons.Contains(EKeys::MiddleMouseButton) ? DocsCaptureImpl::MiddleButtonBit : 0);
}

bool UDocsCaptureSubsystem::ScreenshotWidget(const TSharedRef<SWidget>& Widget, TArray<FColor>& OutColors, FIntVector& OutSize) const
{
	FSlateApplication& App = FSlateApplication::Get();

	// TakeScreenshot asserts a path to the widget; a hidden widget is a storyboard error, not a crash.
	FWidgetPath Path;
	if (!App.GeneratePathToWidgetUnchecked(Widget, Path))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("Capture: %s is not visible"), *Widget->GetTypeAsString());
		return false;
	}
	// While a modal window is open Slate draws only it and its children (FSlateApplication::PrivateDrawWindows), so a
	// screenshot of any other window gets no pixels.
	const TSharedPtr<SWindow> Modal = App.GetActiveModalWindow();
	const TSharedPtr<SWindow> Owner = App.FindWidgetWindow(Widget);
	if (Modal.IsValid() && Owner != Modal && !(Owner.IsValid() && Owner->IsDescendantOf(Modal)))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("Capture: the dialog '%s' is open, and Slate draws nothing else while it is: "
			"capture the dialog itself (Window(title)) or close it first"), *Modal->GetTitle().ToString());
		return false;
	}
	if (!App.TakeScreenshot(Widget, OutColors, OutSize))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("Capture: TakeScreenshot failed for %s"), *Widget->GetTypeAsString());
		return false;
	}
	for (FColor& Color : OutColors)
	{
		Color.A = DocsCaptureImpl::OpaqueAlpha;
	}
	return true;
}

bool UDocsCaptureSubsystem::SavePng(const TArray<FColor>& Colors, const FIntVector& Size, const FString& FilePath) const
{
	IFileManager::Get().MakeDirectory(*FPaths::GetPath(FilePath), /*Tree*/ true);
	const FImageView Image(Colors.GetData(), Size.X, Size.Y);
	if (!FImageUtils::SaveImageByExtension(*FilePath, Image))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("Capture: cannot write %s"), *FilePath);
		return false;
	}
	return true;
}

bool UDocsCaptureSubsystem::CaptureWidget(const TSharedRef<SWidget>& Widget, const FString& FilePath) const
{
	TArray<FColor> Colors;
	FIntVector Size;
	return ScreenshotWidget(Widget, Colors, Size) && SavePng(Colors, Size, FilePath);
}

bool UDocsCaptureSubsystem::CaptureWindow(const FString& FilePath)
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	if (!ensureMsgf(Root.IsValid(), TEXT("DocsCapture: no main window")))
	{
		return false;
	}
	TArray<FColor> Colors;
	FIntVector Size;
	if (!ScreenshotWidget(Root.ToSharedRef(), Colors, Size))
	{
		return false;
	}

	// The windows over the main one, back to front: after it in Slate's order (children follow their parent, a window
	// brought to the front moves to the end). Each is drawn by itself and pasted at its place, cut to the main window.
	TArray<TSharedRef<SWindow>> Windows;
	FSlateApplication::Get().GetAllVisibleWindowsOrdered(Windows);
	const int32 RootIndex = Windows.IndexOfByKey(Root.ToSharedRef());
	if (!ensureMsgf(RootIndex != INDEX_NONE, TEXT("DocsCapture: the main window is not among the visible windows")))
	{
		return false;
	}
	const FVector2D Origin(Root->GetPositionInScreen());
	for (int32 Index = RootIndex + 1; Index < Windows.Num(); ++Index)
	{
		const TSharedRef<SWindow>& Window = Windows[Index];
		if (!DocsCaptureImpl::IsPastedOverMainWindow(*Window))
		{
			continue;
		}
		TArray<FColor> Over;
		FIntVector OverSize;
		if (!ScreenshotWidget(Window, Over, OverSize))
		{
			UE_LOG(LogDocsCapture, Error, TEXT("CaptureWindow: the window '%s' over the main one could not be captured"),
				*Window->GetTitle().ToString());
			return false;
		}
		const FIntPoint At = (FVector2D(Window->GetPositionInScreen()) - Origin).IntPoint();
		for (int32 Y = FMath::Max(0, -At.Y); Y < OverSize.Y && At.Y + Y < Size.Y; ++Y)
		{
			for (int32 X = FMath::Max(0, -At.X); X < OverSize.X && At.X + X < Size.X; ++X)
			{
				Colors[(At.Y + Y) * Size.X + At.X + X] = Over[Y * OverSize.X + X];
			}
		}
	}
	return SavePng(Colors, Size, FilePath);
}

bool UDocsCaptureSubsystem::CaptureTitledWindow(const FString& Title, const FString& FilePath, FIntPoint& OutMin, FIntPoint& OutSize)
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	if (!ensureMsgf(Root.IsValid(), TEXT("DocsCapture: no main window")))
	{
		return false;
	}
	TArray<TSharedRef<SWindow>> Windows;
	FSlateApplication::Get().GetAllVisibleWindowsOrdered(Windows);
	TArray<FString> Titles;
	for (const TSharedRef<SWindow>& Window : Windows)
	{
		const FString WindowTitle = Window->GetTitle().ToString();
		if (WindowTitle == Title)
		{
			OutMin = (FVector2D(Window->GetPositionInScreen()) - FVector2D(Root->GetPositionInScreen())).IntPoint();
			OutSize = FVector2D(Window->GetSizeInScreen()).IntPoint();
			return CaptureWidget(Window, FilePath);
		}
		Titles.Add(FString::Printf(TEXT("'%s'"), *WindowTitle));
	}
	UE_LOG(LogDocsCapture, Error, TEXT("CaptureTitledWindow: no visible window titled '%s'; visible: %s"), *Title,
		*FString::Join(Titles, TEXT(", ")));
	return false;
}

bool UDocsCaptureSubsystem::ReshapeTitledWindow(const FString& Title, FIntPoint Size)
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	if (!ensureMsgf(Root.IsValid(), TEXT("DocsCapture: no main window")))
	{
		return false;
	}
	TArray<TSharedRef<SWindow>> Windows;
	FSlateApplication::Get().GetAllVisibleWindowsOrdered(Windows);
	for (const TSharedRef<SWindow>& Window : Windows)
	{
		if (Window->GetTitle().ToString() == Title && Window != Root)
		{
			Window->ReshapeWindow(Root->GetPositionInScreen(), FVector2D(Size));
			return true;
		}
	}
	UE_LOG(LogDocsCapture, Error, TEXT("ReshapeTitledWindow: no visible window titled '%s' beside the main one"), *Title);
	return false;
}

bool UDocsCaptureSubsystem::CaptureViewport(const FString& FilePath)
{
	const TSharedPtr<IAssetViewport> Viewport = GetLevelViewport();
	const TSharedPtr<SViewport> Widget = Viewport.IsValid() ? Viewport->GetViewportWidget().Pin() : nullptr;
	if (!Widget.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("CaptureViewport: no active level viewport"));
		return false;
	}
	return CaptureWidget(Widget.ToSharedRef(), FilePath);
}

bool UDocsCaptureSubsystem::CaptureWidgetAt(const FVector2D& WindowPixel, const FString& WidgetType, const FString& FilePath)
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	if (!ensureMsgf(Root.IsValid(), TEXT("DocsCapture: no main window")))
	{
		return false;
	}
	FSlateApplication& App = FSlateApplication::Get();
	const FVector2D Screen = FVector2D(Root->GetPositionInScreen()) + WindowPixel;
	const FWidgetPath Path = App.LocateWindowUnderMouse(Screen, App.GetInteractiveTopLevelWindows());
	for (int32 Index = Path.Widgets.Num() - 1; Index >= 0; --Index)
	{
		const TSharedRef<SWidget>& Widget = Path.Widgets[Index].Widget;
		if (WidgetType.IsEmpty() || Widget->GetTypeAsString() == WidgetType)
		{
			return CaptureWidget(Widget, FilePath);
		}
	}
	UE_LOG(LogDocsCapture, Error, TEXT("CaptureWidgetAt: no %s under (%.0f, %.0f)"), *WidgetType, WindowPixel.X, WindowPixel.Y);
	return false;
}

TSharedPtr<SDockTab> UDocsCaptureSubsystem::FindVisibleTab(const FString& TabLabel, TArray<FString>& OutVisibleLabels) const
{
	FSlateApplication& App = FSlateApplication::Get();
	TArray<TSharedRef<SWindow>> Windows;
	App.GetAllVisibleWindowsOrdered(Windows);

	// Breadth-first over every visible window; a tab whose content is not on screen (a back tab) is skipped.
	TArray<TSharedRef<SWidget>> Queue;
	for (const TSharedRef<SWindow>& Window : Windows)
	{
		Queue.Add(Window);
	}
	TSharedPtr<SDockTab> Found;
	for (int32 QueueIndex = 0; QueueIndex < Queue.Num(); ++QueueIndex)
	{
		const TSharedRef<SWidget> Widget = Queue[QueueIndex];
		if (Widget->GetType() == DocsCaptureImpl::DockTabType)
		{
			const TSharedRef<SDockTab> Tab = StaticCastSharedRef<SDockTab>(Widget);
			FWidgetPath ContentPath;
			if (App.GeneratePathToWidgetUnchecked(Tab->GetContent(), ContentPath))
			{
				const FString Label = Tab->GetTabLabel().ToString();
				OutVisibleLabels.Add(Label);
				if (Label == TabLabel && !Found.IsValid())
				{
					Found = Tab;
				}
			}
		}
		FChildren* Children = Widget->GetChildren();
		for (int32 ChildIndex = 0; ChildIndex < Children->Num(); ++ChildIndex)
		{
			Queue.Add(Children->GetChildAt(ChildIndex));
		}
	}
	return Found;
}

bool UDocsCaptureSubsystem::GetWidgetRect(const TSharedRef<SWidget>& Widget, FIntPoint& OutMin, FIntPoint& OutSize) const
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	FWidgetPath Path;
	// Any visibility along the path: a text block is often hit-test invisible, yet on screen.
	if (!Root.IsValid() || !FSlateApplication::Get().GeneratePathToWidgetUnchecked(Widget, Path, EVisibility::All) || !Path.IsValid())
	{
		return false;
	}
	const FGeometry& Geometry = Path.Widgets.Last().Geometry;
	OutMin = (FVector2D(Geometry.GetAbsolutePosition()) - FVector2D(Root->GetPositionInScreen())).IntPoint();
	OutSize = FVector2D(Geometry.GetAbsoluteSize()).IntPoint();
	return OutSize.X > 0 && OutSize.Y > 0;
}

bool UDocsCaptureSubsystem::CaptureTab(const FString& TabLabel, const FString& FilePath)
{
	TArray<FString> VisibleLabels;
	const TSharedPtr<SDockTab> Tab = FindVisibleTab(TabLabel, VisibleLabels);
	if (!Tab.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("CaptureTab: no visible tab labelled '%s'; visible tabs: %s"), *TabLabel,
			*FString::Join(VisibleLabels, TEXT(" | ")));
		return false;
	}
	return CaptureWidget(Tab->GetContent(), FilePath);
}

bool UDocsCaptureSubsystem::GetTabRect(const FString& TabLabel, FIntPoint& OutMin, FIntPoint& OutSize) const
{
	TArray<FString> VisibleLabels;
	const TSharedPtr<SDockTab> Tab = FindVisibleTab(TabLabel, VisibleLabels);
	if (!Tab.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("GetTabRect: no visible tab labelled '%s'; visible tabs: %s"), *TabLabel,
			*FString::Join(VisibleLabels, TEXT(" | ")));
		return false;
	}
	if (!GetWidgetRect(Tab->GetContent(), OutMin, OutSize))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("GetTabRect: the content of tab '%s' is not on screen"), *TabLabel);
		return false;
	}
	return true;
}

bool UDocsCaptureSubsystem::FindText(const FString& Text, const FString& TabLabel, int32 Index, FIntPoint& OutMin, FIntPoint& OutSize) const
{
	TArray<TSharedRef<SWidget>> Queue;
	if (TabLabel.IsEmpty())
	{
		// The menus and windows over the main window first, the topmost first (a menu's entry before a same-named
		// control under it), then the main window.
		const TSharedPtr<SWindow> Root = GetRootWindow();
		if (!ensureMsgf(Root.IsValid(), TEXT("DocsCapture: no main window")))
		{
			return false;
		}
		TArray<TSharedRef<SWindow>> Windows;
		FSlateApplication::Get().GetAllVisibleWindowsOrdered(Windows);
		const int32 RootIndex = Windows.IndexOfByKey(Root.ToSharedRef());
		for (int32 WindowIndex = Windows.Num() - 1; WindowIndex > RootIndex; --WindowIndex)
		{
			if (DocsCaptureImpl::IsPastedOverMainWindow(*Windows[WindowIndex]))
			{
				Queue.Add(Windows[WindowIndex]);
			}
		}
		Queue.Add(Root.ToSharedRef());
	}
	else
	{
		TArray<FString> VisibleLabels;
		const TSharedPtr<SDockTab> Tab = FindVisibleTab(TabLabel, VisibleLabels);
		if (!Tab.IsValid())
		{
			UE_LOG(LogDocsCapture, Error, TEXT("FindText: no visible tab labelled '%s'; visible tabs: %s"), *TabLabel,
				*FString::Join(VisibleLabels, TEXT(" | ")));
			return false;
		}
		Queue.Add(Tab->GetContent());
	}

	// Breadth-first, into visible children only; a match must also be arranged on screen (not a switcher's hidden page).
	int32 Matches = 0;
	for (int32 QueueIndex = 0; QueueIndex < Queue.Num(); ++QueueIndex)
	{
		const TSharedRef<SWidget> Widget = Queue[QueueIndex];
		if (Widget->GetType() == DocsCaptureImpl::TextBlockType
			&& StaticCastSharedRef<STextBlock>(Widget)->GetText().ToString() == Text
			&& GetWidgetRect(Widget, OutMin, OutSize))
		{
			if (Matches++ == Index)
			{
				return true;
			}
		}
		FChildren* Children = Widget->GetChildren();
		for (int32 ChildIndex = 0; ChildIndex < Children->Num(); ++ChildIndex)
		{
			const TSharedRef<SWidget> Child = Children->GetChildAt(ChildIndex);
			if (Child->GetVisibility().IsVisible())
			{
				Queue.Add(Child);
			}
		}
	}
	UE_LOG(LogDocsCapture, Error, TEXT("FindText: '%s' #%d not on screen in %s (%d found)"), *Text, Index,
		TabLabel.IsEmpty() ? TEXT("the main window and the windows over it") : *FString::Printf(TEXT("tab '%s'"), *TabLabel), Matches);
	return false;
}

bool UDocsCaptureSubsystem::CloseTab(const FString& TabLabel)
{
	TArray<FString> VisibleLabels;
	const TSharedPtr<SDockTab> Tab = FindVisibleTab(TabLabel, VisibleLabels);
	if (!Tab.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("CloseTab: no visible tab labelled '%s'; visible tabs: %s"), *TabLabel,
			*FString::Join(VisibleLabels, TEXT(" | ")));
		return false;
	}
	if (!Tab->RequestCloseTab())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("CloseTab: tab '%s' refused to close"), *TabLabel);
		return false;
	}
	return true;
}

bool UDocsCaptureSubsystem::CloseTabById(const FName TabId, bool& bOutWasOpen)
{
	// A nomad tab (Project Settings) lives in the global tab manager, a level editor tab in the level editor's: a tab in
	// the background of its stack is found as well as a visible one.
	TSharedPtr<SDockTab> Tab = FGlobalTabmanager::Get()->FindExistingLiveTab(FTabId(TabId));
	if (!Tab.IsValid())
	{
		const FLevelEditorModule& LevelEditor = FModuleManager::LoadModuleChecked<FLevelEditorModule>(TEXT("LevelEditor"));
		if (const TSharedPtr<FTabManager> Tabs = LevelEditor.GetLevelEditorTabManager())
		{
			Tab = Tabs->FindExistingLiveTab(FTabId(TabId));
		}
	}
	bOutWasOpen = Tab.IsValid();
	if (!bOutWasOpen)
	{
		return true;
	}
	if (!Tab->RequestCloseTab())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("CloseTabById: tab '%s' refused to close"), *TabId.ToString());
		return false;
	}
	return true;
}

bool UDocsCaptureSubsystem::FocusInBlueprintEditor(UObject* GraphOrNode)
{
	if (!Cast<UEdGraph>(GraphOrNode) && !Cast<UEdGraphNode>(GraphOrNode))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("FocusInBlueprintEditor: %s is neither a graph nor a graph node"),
			*GetNameSafe(GraphOrNode));
		return false;
	}
	// The Kismet editor's own path for a graph or a node: finds the owning Blueprint, opens or reuses its editor and
	// brings the graph's document tab to the front, centred on the node when it is one.
	FKismetEditorUtilities::BringKismetToFocusAttentionOnObject(GraphOrNode);
	return true;
}

UEdGraphNode* UDocsCaptureSubsystem::AddRerouteNode(UEdGraph* Graph, FIntPoint Position)
{
	if (!Graph || !Cast<UEdGraphSchema_K2>(Graph->GetSchema()))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("AddRerouteNode: %s is not a Blueprint graph"), *GetNameSafe(Graph));
		return nullptr;
	}
	// The Blueprint schema's own path for a new reroute node (UEdGraphSchema_K2::OnPinConnectionDoubleCicked): placed,
	// its pins made, the Blueprint marked modified.
	return FEdGraphSchemaAction_K2NewNode::SpawnNode<UK2Node_Knot>(Graph, FVector2D(Position), EK2NewNodeFlags::None);
}

bool UDocsCaptureSubsystem::OpenTab(const FName TabId, FString& OutLabel)
{
	const FLevelEditorModule& LevelEditor = FModuleManager::LoadModuleChecked<FLevelEditorModule>(TEXT("LevelEditor"));
	const TSharedPtr<FTabManager> Tabs = LevelEditor.GetLevelEditorTabManager();
	if (!Tabs.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("OpenTab: the level editor has no tab manager yet"));
		return false;
	}
	if (!Tabs->HasTabSpawner(TabId))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("OpenTab: no tab spawner is registered for '%s'"), *TabId.ToString());
		return false;
	}
	const TSharedPtr<SDockTab> Tab = Tabs->TryInvokeTab(FTabId(TabId));
	if (!Tab.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("OpenTab: the spawner of '%s' made no tab"), *TabId.ToString());
		return false;
	}
	OutLabel = Tab->GetTabLabel().ToString();
	return true;
}

FString UDocsCaptureSubsystem::ListVisibleTabs() const
{
	TArray<FString> VisibleLabels;
	FindVisibleTab(FString(), VisibleLabels);
	return FString::Join(VisibleLabels, TEXT("\n"));
}

bool UDocsCaptureSubsystem::GetModalWindowTitle(FString& OutTitle) const
{
	const TSharedPtr<SWindow> Modal = FSlateApplication::Get().GetActiveModalWindow();
	if (!Modal.IsValid())
	{
		return false;
	}
	OutTitle = Modal->GetTitle().ToString();
	return true;
}

bool UDocsCaptureSubsystem::CloseModalWindow()
{
	const TSharedPtr<SWindow> Modal = FSlateApplication::Get().GetActiveModalWindow();
	if (!Modal.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("CloseModalWindow: no dialog is open"));
		return false;
	}
	UE_LOG(LogDocsCapture, Display, TEXT("CloseModalWindow: closing '%s'"), *Modal->GetTitle().ToString());
	Modal->RequestDestroyWindow();
	return true;
}

FString UDocsCaptureSubsystem::ListOtherWindows() const
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	TArray<TSharedRef<SWindow>> Windows;
	FSlateApplication::Get().GetAllVisibleWindowsOrdered(Windows);
	TArray<FString> Titles;
	for (const TSharedRef<SWindow>& Window : Windows)
	{
		// Menus, tooltips and the drag decorator come and go with the pointer: only a normal window stands over the main one.
		if (Window != Root && Window->GetType() == EWindowType::Normal)
		{
			const FVector2D Position(Window->GetPositionInScreen());
			const FVector2D Size(Window->GetSizeInScreen());
			Titles.Add(FString::Printf(TEXT("'%s' at (%.0f, %.0f), %.0f x %.0f"), *Window->GetTitle().ToString(),
				Position.X, Position.Y, Size.X, Size.Y));
		}
	}
	return FString::Join(Titles, TEXT("\n"));
}

FString UDocsCaptureSubsystem::DescribeWidgetsAt(const FVector2D& WindowPixel) const
{
	const TSharedPtr<SWindow> Root = GetRootWindow();
	if (!Root.IsValid())
	{
		return FString();
	}
	FSlateApplication& App = FSlateApplication::Get();
	const FVector2D Origin(Root->GetPositionInScreen());
	const FWidgetPath Path = App.LocateWindowUnderMouse(Origin + WindowPixel, App.GetInteractiveTopLevelWindows());
	FString Result;
	for (int32 Index = 0; Index < Path.Widgets.Num(); ++Index)
	{
		const FArrangedWidget& Arranged = Path.Widgets[Index];
		const FVector2D Min = FVector2D(Arranged.Geometry.GetAbsolutePosition()) - Origin;
		const FVector2D Size(Arranged.Geometry.GetAbsoluteSize());
		Result += FString::Printf(TEXT("%d %s tag=%s rect=(%.0f, %.0f, %.0f x %.0f)\n"), Index,
			*Arranged.Widget->GetTypeAsString(), *Arranged.Widget->GetTag().ToString(), Min.X, Min.Y, Size.X, Size.Y);
	}
	return Result;
}

bool UDocsCaptureSubsystem::ActivateEditorMode(FName ModeId)
{
	FEditorModeTools& Modes = GLevelEditorModeTools();
	if (!Modes.IsModeActive(ModeId))
	{
		Modes.ActivateMode(ModeId);
	}
	if (!Modes.IsModeActive(ModeId))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("ActivateEditorMode: mode '%s' did not activate"), *ModeId.ToString());
		return false;
	}
	return true;
}

bool UDocsCaptureSubsystem::DeactivateEditorMode(FName ModeId)
{
	FEditorModeTools& Modes = GLevelEditorModeTools();
	if (Modes.IsModeActive(ModeId))
	{
		Modes.DeactivateMode(ModeId);
	}
	if (Modes.IsModeActive(ModeId))
	{
		UE_LOG(LogDocsCapture, Error, TEXT("DeactivateEditorMode: mode '%s' is still active"), *ModeId.ToString());
		return false;
	}
	return true;
}

int32 UDocsCaptureSubsystem::GetCompilingAssetCount() const
{
	return FAssetCompilingManager::Get().GetNumRemainingAssets();
}

bool UDocsCaptureSubsystem::SetTransformGizmoVisible(bool bVisible)
{
	const TSharedPtr<IAssetViewport> AssetViewport = GetLevelViewport();
	if (!AssetViewport.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("SetTransformGizmoVisible: no active level viewport"));
		return false;
	}
	FEditorViewportClient& Client = AssetViewport->GetAssetViewportClient();
	Client.ShowWidget(bVisible);
	Client.Invalidate();
	GizmoHiddenViewport = bVisible ? nullptr : AssetViewport;
	return true;
}

bool UDocsCaptureSubsystem::SetGameView(bool bGameView)
{
	const TSharedPtr<IAssetViewport> AssetViewport = GetLevelViewport();
	if (!AssetViewport.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("SetGameView: no active level viewport"));
		return false;
	}
	// The viewport's own toggle, as the G key: the client's SetGameView alone hides the transform gizmo on the way in and
	// does not show it again on the way out, and called while not in Game View it resets the show flags to the editor's
	// defaults. The toggle shows the gizmo again when Game View ends.
	if (AssetViewport->IsInGameView() != bGameView)
	{
		AssetViewport->ToggleGameView();
	}
	AssetViewport->GetAssetViewportClient().Invalidate();
	GameViewViewport = bGameView ? AssetViewport : nullptr;
	return true;
}

bool UDocsCaptureSubsystem::SetViewportDecorations(bool bShown)
{
	const TSharedPtr<IAssetViewport> AssetViewport = GetLevelViewport();
	if (!AssetViewport.IsValid())
	{
		UE_LOG(LogDocsCapture, Error, TEXT("SetViewportDecorations: no active level viewport"));
		return false;
	}
	FEditorViewportClient& Client = AssetViewport->GetAssetViewportClient();
	if (!DecorationsViewport.IsValid())
	{
		bDecorationsGridWas = Client.EngineShowFlags.Grid;
		bDecorationsAxesWas = Client.bDrawAxes;
		DecorationsViewport = AssetViewport;
	}
	// Game View swaps the whole show-flag set and keeps the editor's set aside: the grid set here comes back with it.
	Client.EngineShowFlags.SetGrid(bShown);
	Client.bDrawAxes = bShown;
	Client.Invalidate();
	return true;
}

bool UDocsCaptureSubsystem::IsTransformGizmoVisible() const
{
	const TSharedPtr<IAssetViewport> AssetViewport = GetLevelViewport();
	return AssetViewport.IsValid() && AssetViewport->GetAssetViewportClient().GetShowWidget();
}

FString UDocsCaptureSubsystem::DescribeHitProxyAt(const FVector2D& WindowPixel) const
{
	const TSharedPtr<IAssetViewport> AssetViewport = GetLevelViewport();
	FIntPoint Min;
	FIntPoint Size;
	if (!AssetViewport.IsValid() || !GetViewportRect(Min, Size))
	{
		return TEXT("no active level viewport");
	}
	FEditorViewportClient& Client = AssetViewport->GetAssetViewportClient();
	if (!ensureMsgf(Client.Viewport, TEXT("DocsCapture: the level viewport client has no viewport")))
	{
		return TEXT("no viewport");
	}
	const FIntPoint Pixel = (WindowPixel - FVector2D(Min)).IntPoint();
	HHitProxy* Proxy = Client.Viewport->GetHitProxy(Pixel.X, Pixel.Y);
	FString Result = FString::Printf(TEXT("viewport pixel (%d, %d): %s"), Pixel.X, Pixel.Y,
		Proxy ? Proxy->GetType()->GetName() : TEXT("no hit proxy"));
	if (Proxy && Proxy->IsA(HWidgetAxis::StaticGetType()))
	{
		Result += FString::Printf(TEXT(" axis %d"), static_cast<int32>(static_cast<HWidgetAxis*>(Proxy)->Axis));
	}
	Result += FString::Printf(TEXT("; gizmo axis now %d, mode %d"), static_cast<int32>(Client.GetCurrentWidgetAxis()),
		static_cast<int32>(Client.GetWidgetMode()));
	// The viewport picks the axis a press drags from its hover check, made at the pixel its last cursor query gave
	// (FEditorViewportClient::GetCursor caches it) and only while no editor mode overrides the cursor.
	EMouseCursor::Type ModeCursor = EMouseCursor::Default;
	const bool bModeOverridesCursor = Client.GetModeTools() && Client.GetModeTools()->GetCursor(ModeCursor);
	Result += FString::Printf(TEXT("; cursor query at (%u, %u), cursor visible %d, mode overrides cursor %d"),
		Client.GetCachedMouseX(), Client.GetCachedMouseY(), Client.Viewport->IsCursorVisible() ? 1 : 0,
		bModeOverridesCursor ? 1 : 0);
	return Result;
}

IMPLEMENT_MODULE(FDefaultModuleImpl, DocsCapture)
