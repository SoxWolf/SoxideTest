#!/usr/bin/env python3
"""Writes `motionbricks.onnx` for the engine from NVIDIA's MotionBricks SOMA.

    python3 tools/convert_network.py motionbricks checkpoint contents/motionbricks.onnx

- `motionbricks`: a clone of https://github.com/NVlabs/motionbricks
- `checkpoint`: a download of https://huggingface.co/nvidia/MotionBricks-SOMA-RP-v1

Needs what `tools/onnx` of that clone needs (PyTorch), some 4 GB of memory and
a few minutes. It differs from NVIDIA's own ONNX file in two things: joints
are turned as in a pose with straight arms, which is what the engine counts
from, and the weights take 302 MB instead of 758. Each is the sum of two
numbers of 4 bits: with only one, or with the usual 8 bits, the people now and
then throw their arms and legs about on the way.
"""
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

BLOCK, PARTS = 32, 2
NOTICE = "Licensed by NVIDIA Corporation under the NVIDIA Open Model Agreement. Converted and quantized for the Soxide engine."


def exported(motionbricks, checkpoint, folder):
    """NVIDIA's exporter, with joints that are not turned at rest."""
    package = folder / "motionbricks_onnx"
    shutil.copytree(Path(motionbricks) / "tools" / "onnx", package)
    straight = np.tile(np.eye(3, dtype=np.float32), (30, 1, 1))
    np.savez(package / "assets" / "soma_model_rig.npz", capture_offsets=straight, standard_offsets=straight)
    sys.path.insert(0, str(folder))
    from motionbricks_onnx import export

    export.export_release("soma_fp32", checkpoint, folder / "whole.onnx", True)
    return folder / "whole.onnx"


def smaller(source, target):
    """The matrices of its products as `PARTS` matrices of 4 bits each."""
    import onnx
    from onnx import helper, numpy_helper

    model = onnx.load(source)
    graph = model.graph
    weights = {i.name: i for i in graph.initializer}
    done, nodes = {}, []

    def pack(name, transposed):
        base = name.replace("::", "_").replace("/", "_")
        w = numpy_helper.to_array(weights[name]).astype(np.float32)
        w = w if transposed else w.T  # a row per output
        rows, wide = w.shape
        w = w.reshape(rows, wide // BLOCK, BLOCK)
        for part in range(PARTS):
            most = np.take_along_axis(w, np.abs(w).argmax(-1)[..., None], -1)[..., 0]
            scale = np.where(most == 0, 1, -most / 8).astype(np.float32)
            q = np.clip(np.round(w / scale[..., None]) + 8, 0, 15).astype(np.uint8)
            w = w - (q.astype(np.float32) - 8) * scale[..., None]
            graph.initializer.append(numpy_helper.from_array(q[..., 0::2] | (q[..., 1::2] << 4), f"{base}_q{part}"))
            graph.initializer.append(numpy_helper.from_array(scale, f"{base}_s{part}"))
        return base, wide, rows

    for node in graph.node:
        given = {a.name: helper.get_attribute_value(a) for a in node.attribute}
        gemm = node.op_type == "Gemm" and given.get("alpha", 1) == given.get("beta", 1) == 1 and not given.get("transA")
        matrix = weights.get(node.input[1]) if gemm or node.op_type == "MatMul" else None
        transposed = bool(given.get("transB"))
        if matrix is None or len(matrix.dims) != 2 or matrix.dims[int(transposed)] % BLOCK or np.prod(matrix.dims) < 4096:
            nodes.append(node)
            continue
        if matrix.name not in done:
            done[matrix.name] = pack(matrix.name, transposed)
        base, wide, rows = done[matrix.name]
        terms = [f"{node.output[0]}_part{part}" for part in range(PARTS)]
        for part, term in enumerate(terms):
            nodes.append(helper.make_node("MatMulNBits", [node.input[0], f"{base}_q{part}", f"{base}_s{part}"], [term], name=f"{node.name}_{part}",
                                          domain="com.microsoft", K=wide, N=rows, bits=4, block_size=BLOCK, accuracy_level=1))
        nodes.append(helper.make_node("Sum", terms + list(node.input[2:]), [node.output[0]], name=f"{node.name}_sum"))

    del graph.node[:]
    graph.node.extend(nodes)
    used = {name for node in graph.node for name in node.input}
    kept = [i for i in graph.initializer if i.name in used]
    del graph.initializer[:]
    graph.initializer.extend(kept)
    if not any(o.domain == "com.microsoft" for o in model.opset_import):
        model.opset_import.append(helper.make_opsetid("com.microsoft", 1))
    model.metadata_props.add(key="license", value=NOTICE)
    onnx.save(model, target)


if __name__ == "__main__":
    motionbricks, checkpoint, target = sys.argv[1:]
    with tempfile.TemporaryDirectory(dir=Path(target).resolve().parent) as folder:
        smaller(exported(motionbricks, checkpoint, Path(folder)), target)
