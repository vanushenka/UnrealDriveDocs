"""What the editor scripts of the model figures share (`<figure>.editor.py`): a new level, roads with lanes, the network's
library, and the level written as an MR Network document with the eyes' blocks.

A document of a built junction -- its seams, its inside, its movements and lane arrows -- is written only by the editor. Each
`<figure>.editor.py` builds its scene in a new unsaved level through the plugin's Blueprint library
(`unreal.MetaRoadNetworkLibrary`) and writes it with the eyes' door (`meta.road.Eyes.py document`). Nothing is saved.

    UnrealEditor-Cmd.exe <project>.uproject -run=pythonscript -script=<figure>.editor.py -unattended -nosplash

The document lands at `$DOCS_MODEL_OUT/<figure>.mrn` (default: the project's `Saved/DocsModel/`); copy it beside the figure
spec in `docs/capture/model/`. Scene coordinates are metres of the document's frame: x east, y north, z up.
"""

import os

import unreal

from metaroad_mcp import convert   # the plugin's own grammar of lanes ('Driving:350', 'Sidewalk:200')

LIB = unreal.MetaRoadNetworkLibrary
CM = 100.0
LANE = 'Driving:350'
WALK = 'Sidewalk:200'
TWO_WAY = [LANE, WALK]      # a side of a two-way street: one driving lane and a 2 m sidewalk


class SceneError(RuntimeError):
    """A step of a scene the library refused: the figure would show something else."""


def done(result, what):
    """The operation's result where it did what was asked; its verdict in the log either way."""
    verdict = result.get_editor_property('verdict')
    unreal.log('[docs_model] %s: %s' % (what, verdict))
    if not result.get_editor_property('done'):
        raise SceneError('%s: %s' % (what, verdict))
    return result


def new_level():
    """A new blank level, not saved; its world."""
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def actor(label):
    """A MetaRoad actor of this label at the origin."""
    made = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.MetaRoad, unreal.Vector(0, 0, 0))
    made.set_actor_label(label)
    return made


def world_point(p):
    """A scene point (east, north[, up]) in metres as a world location: Unreal's y runs south."""
    return unreal.Vector(p[0] * CM, -p[1] * CM, (p[2] if len(p) > 2 else 0.0) * CM)


def road(owner, points, left=TWO_WAY, right=TWO_WAY, sections=None, linear=False):
    """A road on `owner` through scene points, its lanes `left` and `right` from the reference line outwards -- or `sections`,
    [(start m, left, right)] -- as the plugin's lane grammar writes them."""
    point_type = unreal.RoadSplinePointType.LINEAR if linear else unreal.RoadSplinePointType.CURVE
    result, made = LIB.add_road_spline(owner, [world_point(p) for p in points], point_type)
    done(result, 'road on %s' % owner.get_actor_label())
    specs = sections or [(0.0, left, right)]
    layout = [convert.section({'s_cm': s * CM, 'left': list(lt), 'right': list(rt)}, made, i) for i, (s, lt, rt) in enumerate(specs)]
    done(LIB.replace_layout(made, layout), 'lanes of a road on %s' % owner.get_actor_label())
    return made


def end(of, high=True):
    """A road's end: its far end (high S) or its start."""
    return LIB.road_end(of, high)


def make_junction(world, ends, what):
    """A junction over these places, its inside built (the Junction tool's Build); its id."""
    return done(LIB.make_junction(world, ends, False, True, True, 600.0), what).get_editor_property('junction_id')


def _metaroads():
    return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a, unreal.MetaRoad)]


def _same(a, b):
    return unreal.GuidLibrary.conv_guid_to_string(a) == unreal.GuidLibrary.conv_guid_to_string(b)


def record(junction):
    """The junction record of this id, from its home actor (read only)."""
    found = [j for a in _metaroads() for j in a.get_editor_property('junctions') if _same(j.get_editor_property('junction_id'), junction)]
    if len(found) != 1:
        raise SceneError('%d records of id %s' % (len(found), junction))
    return found[0]


def road_key(of):
    """The road id of a road or of a place (a road end address) as text: what tells two of them apart."""
    return unreal.GuidLibrary.conv_guid_to_string(of.get_editor_property('road_id'))


def interior_road_ids(junction):
    return list(record(junction).get_editor_property('interior_road_ids'))


def road_by_id(road_id):
    found = [r for a in _metaroads() for r in a.get_components_by_class(unreal.RoadSplineComponent)
             if _same(r.get_editor_property('road_id'), road_id)]
    if len(found) != 1:
        raise SceneError('%d roads of id %s' % (len(found), road_id))
    return found[0]


def write_document(world, name):
    """The level as `<out>/<name>.mrn` with the eyes' blocks; its path."""
    out = os.environ.get('DOCS_MODEL_OUT') or os.path.join(unreal.Paths.project_saved_dir(), 'DocsModel')
    out = os.path.abspath(out).replace('\\', '/')
    os.makedirs(out, exist_ok=True)
    written, end_word, lines = unreal.MetaRoadEyesLibrary.look(world, ['document', '-Out=' + out])
    paths = [line.split(' wrote ', 1)[1].split(' (', 1)[0] for line in lines if ' wrote ' in line and '.mrn' in line]
    if not written or len(paths) != 1:
        raise SceneError('the door wrote no document (%s): %s' % (end_word, ' | '.join(lines)))
    target = os.path.join(out, name + '.mrn')
    os.replace(paths[0], target)
    unreal.log('[docs_model] wrote %s' % target)
    return target
