# -*- coding: ascii -*-
"""engine.plugins -- the engine plugin registry package (rwf-plugins/1).

This package is the openness contract of the engine: anything embeddable
(tool, face, plain function) enters a wave run by registration here, with
zero engine change.  The public surface is thin on purpose:

    PLUGIN_SLOTS      the five fixed stages (shared with engine/rwf_spec.py)
    register_face     bind a face name to an in-process callable
    unregister_face   drop one binding
    bound_faces       sorted snapshot of current bindings
    validate_registry validate one decoded registry object (red list)
    load_registry     load + validate the registry file (or raise reds)
    run_stage         run one stage: plugins in order, else built-in
    StageResult       ordered outcome of one stage run
    RegistryRedError  registry-level reds (two-form signature lines)
    PluginStageError  runtime plugin failure (names plugin + slot)

Command-line entry: run this package's registry.py directly
(`python -I engine/plugins/registry.py selftest`).
"""

from .registry import (
    PLUGIN_SLOTS,
    PluginStageError,
    RegistryRedError,
    StageResult,
    bound_faces,
    load_registry,
    register_face,
    run_stage,
    unregister_face,
    validate_registry,
)

__all__ = [
    "PLUGIN_SLOTS",
    "PluginStageError",
    "RegistryRedError",
    "StageResult",
    "bound_faces",
    "load_registry",
    "register_face",
    "run_stage",
    "unregister_face",
    "validate_registry",
]
