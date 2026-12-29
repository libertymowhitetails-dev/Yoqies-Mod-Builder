from pathlib import Path
from asset_store import AssetArchive as ZipFile
ASSETS=Path(__file__).with_name('lodge_assets.zip')
LIMIT='settings/hp_settings/trophy_lodge_settings.bin'
LEGACY=['settings/hp_settings/trophy_lodge_settings.bin', 'editor/entities/hp_tropy_items/caribou_trophy_female.ee', 'editor/entities/hp_tropy_items/caribou_trophy_female.epe', 'editor/entities/hp_tropy_items/chamois_trophy_female.ee', 'editor/entities/hp_tropy_items/chamois_trophy_female.epe', 'editor/entities/hp_tropy_items/feral_goat_trophy_female.ee', 'editor/entities/hp_tropy_items/feral_goat_trophy_female.epe', 'editor/entities/hp_tropy_items/gemsbok_trophy_female.ee', 'editor/entities/hp_tropy_items/gemsbok_trophy_female.epe', 'editor/entities/hp_tropy_items/reindeer_trophy_female.ee', 'editor/entities/hp_tropy_items/reindeer_trophy_female.epe', 'settings/hp_settings/hybrid_mount_recipes.bin', 'worlds/world2/locations/hp_trophyworld/lodges/lodge_type_1.bl', 'worlds/world2/locations/hp_trophyworld/lodges/lodge_type_1.blo', 'worlds/world2/locations/hp_trophyworld/lodges/lodge_type_2.bl', 'worlds/world2/locations/hp_trophyworld/lodges/lodge_type_2.blo']
def allowed_paths():
 with ZipFile(ASSETS) as z:return frozenset(z.namelist()) | frozenset(LEGACY)
def payload(unlimited, anywhere):
 with ZipFile(ASSETS) as z:return {n:z.read(n) for n in z.namelist() if (unlimited if n==LIMIT else anywhere)}
