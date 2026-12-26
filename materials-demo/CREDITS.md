# Credits

Everything here is free to use and to share. The flat, the guitar and its
amplifier, the glass, the lemons and the rug are written by
`tools/make_loft.py`. The rest was modelled or photographed by others and is in
the public domain (CC0 1.0).

## Poly Haven

Made smaller, taken from the npm package `fitout-assets`.

| File | Author | Source |
|---|---|---|
| `meshes/plant.glb` | Rico Cilliers | https://polyhaven.com/a/potted_plant_01 |
| `meshes/plant in a basket.glb` | Rico Cilliers | https://polyhaven.com/a/potted_plant_02 |
| `meshes/small plant.glb` | James Ray Cock | https://polyhaven.com/a/potted_plant_04 |
| `meshes/cabinet.glb` | Patrik Pangerl | https://polyhaven.com/a/modern_wooden_cabinet |
| `meshes/books.glb` | John Malcolm | https://polyhaven.com/a/book_encyclopedia_set_01 |
| `meshes/vase.glb` | James Ray Cock | https://polyhaven.com/a/ceramic_vase_03 |
| `meshes/bowl vase.glb` | James Ray Cock | https://polyhaven.com/a/ceramic_vase_01 |
| `meshes/landscape.glb` | James Ray Cock | https://polyhaven.com/a/hanging_picture_frame_02 |
| `meshes/picture.glb` | James Ray Cock | https://polyhaven.com/a/hanging_picture_frame_01 |
| `meshes/lamp.glb` | Kuutti Siitonen | https://polyhaven.com/a/hanging_industrial_lamp |
| `meshes/armchair.glb` | Kuutti Siitonen | https://polyhaven.com/a/mid_century_lounge_chair |
| `meshes/sofa.glb` | Kirill Sannikov | https://polyhaven.com/a/sofa_02 |
| `meshes/coffee table.glb` | Ulan Cabanilla | https://polyhaven.com/a/coffee_table_round_01 |
| `meshes/round table.glb` | Ulan Cabanilla | https://polyhaven.com/a/round_wooden_table_02 |
| `meshes/shelves.glb` | Ulan Cabanilla | https://polyhaven.com/a/steel_frame_shelves_03 |
| `meshes/chair.glb` | James Ray Cock | https://polyhaven.com/a/dining_chair_02 |
| `textures/white_brick_*.jpg` | Charlotte Baglioni | https://polyhaven.com/a/whitewashed_brick |
| `textures/red_brick_*.jpg` | Rob Tuytel | https://polyhaven.com/a/large_red_bricks |
| `textures/parquet_*.jpg` | Jenelle van Heerden, Sergej Majboroda | https://polyhaven.com/a/herringbone_parquet |
| `textures/plaster_*.jpg` | Rob Tuytel | https://polyhaven.com/a/white_plaster_02 |
| `textures/walnut_*.jpg` | Jenelle van Heerden | https://polyhaven.com/a/walnut_veneer |
| `textures/leather_*.jpg` | Rob Tuytel | https://polyhaven.com/a/brown_leather |
| `textures/carpet_*.jpg` | colormass, Rico Cilliers | https://polyhaven.com/a/poly_wool_herringbone |

## MakeHuman

The person (`skin`, `eyes`, `hair`, `brows`, `lashes`, `dress` in `meshes/` and
`textures/`) is made from the data of [MakeHuman](http://www.makehumancommunity.org),
released under CC0 by Data Collection AB, Joel Palmius and Jonas Hauquier; the
dress is by Margaret Toigo. Taken from the npm package `ara3d-data`.

## The folder `make_loft.py` asks for

- `people/`: the folder `package/assets` of `npm pack ara3d-data`.
- `furniture/`: the models above as plain `.glb` files with JPEG pictures.
- `scans/`: the surfaces above as `<name>.color.png`, `<name>.normal.png` and
  `<name>.orm.png`, for instance `wall.brick-red.color.png`.

`npm pack fitout-assets` holds the last two, packed with Meshopt and WebP:
`gltf-transform` unpacks them. To change the scene only, `--scene` needs none
of it.
