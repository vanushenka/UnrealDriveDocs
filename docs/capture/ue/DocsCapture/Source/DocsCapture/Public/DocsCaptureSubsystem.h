#pragma once

#include "CoreMinimal.h"
#include "EditorSubsystem.h"
#include "InputCoreTypes.h"
#include "Templates/SharedPointer.h"

#include "DocsCaptureSubsystem.generated.h"


class FDocsCaptureInputBlocker;
class IAssetViewport;
class SDockTab;
class SWidget;
class SWindow;
class UEdGraph;
class UEdGraphNode;

/** A mouse button a storyboard presses. */
UENUM(BlueprintType)
enum class EDocsCaptureButton : uint8
{
	Left,
	Right,
	Middle
};

/**
 * Drives the level editor like a person for documentation captures and saves what the screen shows.
 *
 * Input is injected at Slate level through a faux cursor, so the hardware pointer never moves and the editor need not
 * be in the foreground. Every position is in window pixels: physical pixels from the top-left corner of the level
 * editor's main window, the same pixels a window capture holds.
 *
 * In Python: unreal.get_editor_subsystem(unreal.DocsCaptureSubsystem). A function that returns bool with out values
 * gives None in Python when it fails, else the out values.
 */
UCLASS()
class UDocsCaptureSubsystem : public UEditorSubsystem
{
	GENERATED_BODY()

public:
	virtual void Deinitialize() override;

	/**
	 * Starts a session: the cursor user gets a faux cursor, Slate treats the application as active (a viewport takes
	 * mouse capture only then), real mouse events over the editor are swallowed, background throttling is off.
	 */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool BeginSession();

	/** Releases held buttons and keys, gives the real mouse back and restores the throttling setting. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	void EndSession();

	UFUNCTION(BlueprintPure, Category = "DocsCapture")
	bool IsSessionActive() const { return bSessionActive; }

	// -- Window and viewport geometry --

	/** Restores the main window if maximised and gives it this outer size in physical pixels. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	void SetWindowSize(int32 Width, int32 Height);

	UFUNCTION(BlueprintPure, Category = "DocsCapture")
	FIntPoint GetWindowSize() const;

	/** The main window's DPI scale: 1 means one Slate unit per physical pixel. */
	UFUNCTION(BlueprintPure, Category = "DocsCapture")
	float GetWindowDpiScale() const;

	/** The active level viewport's rectangle in window pixels. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool GetViewportRect(FIntPoint& OutMin, FIntPoint& OutSize) const;

	/** Projects a world position through the active level viewport's camera; fails for a point behind the camera. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool WorldToWindowPixel(const FVector& WorldPosition, FVector2D& OutWindowPixel) const;

	// -- Input (a session must be active) --

	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool PointerMove(const FVector2D& WindowPixel);

	/** Moves to the pixel first when the pointer is elsewhere, as a hand does, then presses or releases. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool PointerButton(const FVector2D& WindowPixel, EDocsCaptureButton Button, bool bDown);

	/** Delta in wheel notches: positive scrolls up (away from the user). */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool PointerWheel(const FVector2D& WindowPixel, float Delta);

	/** Presses or releases a key by its FKey name (SpaceBar, LeftShift, LeftControl, LeftAlt, A, Escape...). A held
	 *  modifier key is carried by every later pointer and key event. Keys go to the widget with keyboard focus. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool KeyEvent(FName KeyName, bool bDown);

	/** Sends one character event per character to the focused widget (text boxes). */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool TypeText(const FString& Text);

	/** Gives keyboard focus to the active level viewport, as a click into it would. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool FocusViewport();

	/** The pointer position injected last and the held buttons: bit 0 left, bit 1 right, bit 2 middle. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	void GetPointerState(FVector2D& OutWindowPixel, int32& OutButtonMask) const;

	/**
	 * A button event sent at the start of the next frame's input, outside the caller: for a click that opens a modal
	 * window (a dialog runs its own loop inside the event that opens it, and the storyboard must go on ticking inside
	 * that loop, not inside its own call).
	 */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool QueueButton(const FVector2D& WindowPixel, EDocsCaptureButton Button, bool bDown);

	/** Called by the input blocker each frame: sends the queued button events. */
	void DispatchQueuedButtons();

	// -- Capture to PNG, as the screen shows it (UI and viewport composited) --

	/**
	 * Captures the main window with every menu and window that stands over it pasted at its place (a drop-down or a
	 * context menu, a dialog, a floating tab's window), as the screen shows them; tooltips are left out.
	 */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CaptureWindow(const FString& FilePath);

	/**
	 * Captures the visible window with exactly this title (a dialog, an asset editor, a floating tab's window); its
	 * rectangle relative to the main window's corner goes to OutMin / OutSize.
	 */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CaptureTitledWindow(const FString& Title, const FString& FilePath, FIntPoint& OutMin, FIntPoint& OutSize);

	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CaptureViewport(const FString& FilePath);

	/** Captures the leafmost widget of this Slate type under the pixel (the leaf itself when the type is empty). */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CaptureWidgetAt(const FVector2D& WindowPixel, const FString& WidgetType, const FString& FilePath);

	/** Captures the content of the visible docked tab with this label (a mode's panel, Details, Outliner). */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CaptureTab(const FString& TabLabel, const FString& FilePath);

	/** The widgets under the pixel, root to leaf, one per line: type, tag and rectangle in window pixels. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	FString DescribeWidgetsAt(const FVector2D& WindowPixel) const;

	// -- Finding widgets, in window pixels --

	/** The rectangle of the visible docked tab's content with this label (a mode's panel, Details, Outliner). */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool GetTabRect(const FString& TabLabel, FIntPoint& OutMin, FIntPoint& OutSize) const;

	/**
	 * The rectangle of the Nth (from 0, in tree order) on-screen text block that shows exactly this text, inside the content
	 * of the visible docked tab with this label; when the label is empty, in the menus and windows over the main window
	 * (the topmost first), then in the main window.
	 */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool FindText(const FString& Text, const FString& TabLabel, int32 Index, FIntPoint& OutMin, FIntPoint& OutSize) const;

	/** Closes the visible docked tab with this label, as its close button does; fails when no such tab is visible. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CloseTab(const FString& TabLabel);

	/**
	 * Opens (or brings to front) a tab by its id through the level editor's tab manager, as its Window menu entry does:
	 * the level editor's tabs (LevelEditorSceneOutliner, LevelEditorSelectionDetails ...) and the nomad tabs
	 * (ProjectSettings, OutputLog ...). OutLabel is the opened tab's label; fails when no spawner knows the id.
	 */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool OpenTab(const FName TabId, FString& OutLabel);

	/** Closes the tab of this id (a nomad tab such as ProjectSettings, or a level editor tab) whether it is in front of its
	 *  stack or behind another; bOutWasOpen says whether there was one. Fails when the tab refuses to close. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CloseTabById(const FName TabId, bool& bOutWasOpen);

	/** Brings a Blueprint graph (an event graph, a function or an override) to the front of its Blueprint's editor,
	 *  opening the editor when it is closed: what a double-click on the graph in My Blueprint does. Given a node, its
	 *  graph comes to the front with the view centred on the node at the zoom it has, the node selected. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool FocusInBlueprintEditor(UObject* GraphOrNode);

	/** Adds a reroute node to a Blueprint graph with its top-left corner at Position (graph units), as a double-click on
	 *  a wire does; its pins are InputPin and OutputPin and take the type of the first wire. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	UEdGraphNode* AddRerouteNode(UEdGraph* Graph, FIntPoint Position);

	/** Gives the visible window titled Title (an asset editor's window of its own) an outer size in physical pixels,
	 *  its top-left corner at the main window's, so it stays on the main window's screen. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool ReshapeTitledWindow(const FString& Title, FIntPoint Size);

	/** The labels of every visible docked tab, one per line. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	FString ListVisibleTabs() const;

	/**
	 * The titles of the visible normal windows of the editor other than the main one (a floating tab's window, a dialog;
	 * not a menu or a tooltip), one per line. Injected input goes to the topmost window under the pointer, as a person's does: such a window over the
	 * main one takes the storyboard's clicks.
	 */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	FString ListOtherWindows() const;

	/** The title of the modal window (a dialog) open now; false when none is. Inside its loop the editor's own tick (asset
	 *  compilation, the level viewport) does not run, and Slate draws only the dialog. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool GetModalWindowTitle(FString& OutTitle) const;

	/** Closes the modal window open now, as its close button does; fails when none is open. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool CloseModalWindow();

	// -- Editor --

	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool ActivateEditorMode(FName ModeId);

	/** Leaves the editor mode when it is active (the level editor falls back to its default mode). */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool DeactivateEditorMode(FName ModeId);

	/** Assets the editor still compiles (shaders, textures, meshes): until 0, a material may draw as the default one. */
	UFUNCTION(BlueprintPure, Category = "DocsCapture")
	int32 GetCompilingAssetCount() const;

	/** Shows or hides the level viewport's transform gizmo (drawing and hit-testing); shown again when the session ends. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool SetTransformGizmoVisible(bool bVisible);

	/** Game View of the level viewport (the editor's G key): only what a game draws -- no gizmo, no component visualizers,
	 *  no editor-only primitives. Left again when the session ends. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool SetGameView(bool bGameView);

	/** The level viewport's ground grid (the Grid show flag) and the axis triad in its lower-left corner, shown or hidden;
	 *  what they were is put back when the session ends. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	bool SetViewportDecorations(bool bShown);

	UFUNCTION(BlueprintPure, Category = "DocsCapture")
	bool IsTransformGizmoVisible() const;

	/** The level viewport's hit proxy under the pixel (its type; for a gizmo arrow its EAxisList value) and the gizmo's current axis. */
	UFUNCTION(BlueprintCallable, Category = "DocsCapture")
	FString DescribeHitProxyAt(const FVector2D& WindowPixel) const;

	/** Called each frame by the input blocker: puts the faux cursor and the active state back if real input took them,
	 *  and keeps the level viewport realtime. */
	void ReassertSessionState();

private:
	TSharedPtr<SWindow> GetRootWindow() const;
	TSharedPtr<IAssetViewport> GetLevelViewport() const;
	/** The session's realtime override on the active level viewport: added once, removed at the session's end. */
	void HoldViewportRealtime();
	void ReleaseViewportRealtime();
	bool PrepareInjection(TSharedPtr<SWindow>& OutRoot);
	bool CaptureWidget(const TSharedRef<SWidget>& Widget, const FString& FilePath) const;
	/** The widget as the screen shows it, opaque; false (logged) when it is not visible or the renderer refuses. */
	bool ScreenshotWidget(const TSharedRef<SWidget>& Widget, TArray<FColor>& OutColors, FIntVector& OutSize) const;
	bool SavePng(const TArray<FColor>& Colors, const FIntVector& Size, const FString& FilePath) const;
	/** The visible docked tab with this label; the labels of every visible tab go to OutVisibleLabels. */
	TSharedPtr<SDockTab> FindVisibleTab(const FString& TabLabel, TArray<FString>& OutVisibleLabels) const;
	/** The widget's rectangle in window pixels, from a fresh path to it; false when it is not on screen. */
	bool GetWidgetRect(const TSharedRef<SWidget>& Widget, FIntPoint& OutMin, FIntPoint& OutSize) const;

	bool bSessionActive = false;
	bool bSavedThrottleWhenNotForeground = false;
	bool bHasPointer = false;
	FVector2D LastScreenPosition = FVector2D::ZeroVector;
	FVector2D LastWindowPixel = FVector2D::ZeroVector;
	TSet<FKey> PressedButtons;
	TSet<FKey> HeldKeys;
	TSharedPtr<FDocsCaptureInputBlocker> InputBlocker;
	TWeakPtr<IAssetViewport> RealtimeViewport;
	struct FQueuedButton
	{
		FVector2D WindowPixel;
		EDocsCaptureButton Button;
		bool bDown;
	};
	TArray<FQueuedButton> QueuedButtons;
	/** The viewport whose gizmo the session hid, to show it again at the session's end. */
	TWeakPtr<IAssetViewport> GizmoHiddenViewport;
	/** The viewport the session put in Game View, to take it out at the session's end. */
	TWeakPtr<IAssetViewport> GameViewViewport;
	/** The viewport whose grid and axis triad the session hid, and what they were, to put them back at the session's end. */
	TWeakPtr<IAssetViewport> DecorationsViewport;
	bool bDecorationsGridWas = true;
	bool bDecorationsAxesWas = true;
};
