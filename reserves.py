# Provisional navigation groups, not verified reserve-specific game data.
RESERVES = {
'Layton Lake District':'black_bear blacktail_deer coyote jackrabbit mallard moose roosevelt_elk whitetail_deer',
'Hirschfelden':'canada_goose eu_bison eu_rabbit fallow_deer red_deer red_fox roe_deer wild_boar pheasant',
'Medved-Taiga':'eurasian_brown_bear eurasian_lynx moose reindeer siberian_musk_deer gray_wolf western_capercaillie',
'Vurhonga Savanna':'cape_buffalo gemsbok lesser_kudu lion scrub_hare springbok warthog blue_wildebeest sidestriped_jackal',
'Parque Fernando':'axis_deer blackbuck cinnamon_teal mule_deer puma red_deer water_buffalo',
'Yukon Valley':'caribou gray_wolf grizzly_bear harlequin_duck moose plains_bison red_fox',
'Cuatro Colinas':'beceite_ibex gredos_ibex ronda_ibex southeastern_ibex iberian_mouflon iberian_wolf red_deer roe_deer wild_boar eu_hare pheasant',
'Silver Ridge Peaks':'bighorn_sheep black_bear mountain_goat puma mule_deer plains_bison prong_horn rockymountain_elk wild_turkey',
'Te Awaroa':'chamois fallow_deer feral_goat feral_pig red_deer sika_deer eu_rabbit wild_turkey',
'Rancho del Arroyo':'antelope_jackrabbit bighorn_sheep coyote collared_peccary mexican_bobcat mule_deer pheasant rio_grande_turkey whitetail_deer',
'Mississippi Acres':'american_alligator black_bear bobcat eastern_cottontail_rabbit eastern_wild_turkey gray_fox green_wing_teal northern_bobwhite_quail raccoon whitetail_deer wild_hog',
'Revontuli Coast':'raccoon_dog eurasian_brown_bear eurasian_lynx moose whitetail_deer mountain_hare black_grouse hazel_grouse western_capercaillie willow_ptarmigan rock_ptarmigan canada_goose greylag_goose tundra_bean_goose mallard goldeneye tufted_duck eurasian_wigeon eurasian_teal',
'New England Mountains':'black_bear bobcat coyote eastern_cottontail_rabbit eastern_wild_turkey gray_fox moose raccoon red_fox whitetail_deer mallard goldeneye green_wing_teal northern_bobwhite_quail pheasant',
'Emerald Coast':'banteng eastern_grey_kangaroo saltwater_crocodile feral_goat feral_pig fallow_deer red_deer axis_deer hog_deer javan_rusa sambar magpie_goose stubble_quail red_fox',
'Sundarpatan':'barasingha bengal_tiger blackbuck blue_sheep northern_red_muntjac nilgai snow_leopard tahr tibetan_fox water_buffalo wild_yak woolly_hare',
'Salzwiesen Park':'raccoon_dog raccoon red_fox european_badger eu_rabbit eu_hare pheasant greylag_goose canada_goose tundra_bean_goose mallard goldeneye tufted_duck eurasian_wigeon eurasian_teal gadwall ferruginous_duck',
'Askiy Ridge':'woodland_caribou wood_bison manitoban_elk north_american_beaver american_mink red_squirrel moose gray_wolf black_bear grizzly_bear',
}
RESERVES['Goodnight Ranch']='ankole_watusi axis_deer barasingha blackbuck desert_bighorn_sheep fallow_deer nilgai pere_davids_deer plains_bison prong_horn rio_grande_turkey rockymountain_elk sambar scimitar_horned_oryx whitetail_deer wild_hog'
RESERVES={k:v.split() for k,v in RESERVES.items()}
