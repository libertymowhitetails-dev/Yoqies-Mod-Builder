# Adapted from RyMaxim COTW Mod Builder 2.10.0, MIT; see REFERENCE_LICENSE.txt
from modbuilder import mods2
def name_to_key(skill: str) -> str:
    skill = format_shorthand(skill)
    return '_'.join(skill.lower().split(' '))

def key_to_name(skill: str) -> str:
    skill = format_shorthand(skill)
    return ' '.join(skill.split('_')).title()

def get_skill_options(skill: str) -> list[dict]:
    skill = format_shorthand(skill)
    try:
        return globals()[f'render_{skill}']()
    except:
        return []

def render_pack_mule() -> list[dict]:
    return [{'name': 'Weight', 'min': 23, 'max': 1000, 'default': 23, 'initial': 1000, 'increment': 1}]

def format_pack_mule(options: dict) -> str:
    return f"Enhanced Pack Mule ({int(options['weight'])}kg)"

def process_pack_mule(options: dict) -> list[dict]:
    weight = min(options['weight'], 999)
    return [{'sheet': 'skills_strategic', 'coordinates': 'G11', 'value': f'set_player_carry_capacity({weight})'}]

def render_soft_feet() -> list[dict]:
    return [{'name': 'Soft Feet Percent', 'min': 0, 'max': 100, 'default': 20, 'initial': 100, 'increment': 1}]

def format_soft_feet(options: dict) -> str:
    sound = options['soft_feet_percent']
    return f'Enhanced Soft Feet (-{int(sound)}%)'

def process_soft_feet(options: dict) -> list[dict]:
    footstep_noise_value = round(1.0 - options.get('footstep_noise_reduction', options.get('soft_feet_percent', 20)) / 100, 1)
    vegetation_noise_value = round(1.0 - options.get('vegetation_noise_reduction', options.get('soft_feet_percent', 20)) / 100, 1)
    return [{'sheet': 'skills_active', 'coordinates': 'G7', 'value': f'set_material_noise_multiplier({footstep_noise_value})'}, {'sheet': 'skills_active', 'coordinates': 'I7', 'value': f'set_material_noise_multiplier({footstep_noise_value}), set_vegetation_noise_multiplier({vegetation_noise_value})'}]

def render_impact_resistance() -> list[dict]:
    return [{'name': 'Fall Damage Reduction Percent', 'min': 20, 'max': 100, 'default': 20, 'initial': 100, 'increment': 10}]

def format_impact_resistance(options: dict) -> str:
    damage_reduce = options['fall_damage_reduction_percent']
    return f'Enhanced Impact Resistance (-{int(damage_reduce)}%)'

def process_impact_resistance(options: dict) -> list[dict]:
    updated_value = round(1.0 - options['fall_damage_reduction_percent'] / 100, 1)
    return [{'sheet': 'skills_passive', 'coordinates': 'G5', 'value': f'reduce_player_fall_damage({updated_value})'}]

def render_haggle() -> list[dict]:
    return [{'name': 'Haggle Percent', 'min': 5, 'max': 100, 'default': 5, 'initial': 100, 'increment': 1}]

def format_haggle(options: dict) -> str:
    haggle = options['haggle_percent']
    return f'Enhanced Haggle (-{int(haggle)}%)'

def process_haggle(options: dict) -> list[dict]:
    updated_value = int(options['haggle_percent'])
    return [{'sheet': 'skills_passive', 'coordinates': 'G14', 'value': f'haggle({updated_value})'}]

def render_keen_eye() -> list[dict]:
    return [{'name': 'Cooldown Seconds', 'min': 1, 'max': 1800, 'default': 1800, 'initial': 10, 'increment': 1}, {'name': 'Zone Distance', 'min': 500, 'max': 10000, 'default': 500, 'increment': 100, 'note': 'Meters'}, {'name': 'Min Number of Zones', 'min': 2, 'max': 99, 'default': 2, 'increment': 1}, {'name': 'Max Number of Zones', 'min': 2, 'max': 99, 'default': 2, 'increment': 1}, {'name': 'Animal Distance', 'min': 500, 'max': 990, 'default': 500, 'increment': 10, 'note': 'Requires level 2 "Keen Eye" skill'}, {'name': 'Min Number of Animals', 'min': 1, 'max': 99, 'default': 1, 'increment': 1, 'note': 'Requires level 2 "Keen Eye" skill'}, {'name': 'Max Number of Animals', 'min': 3, 'max': 99, 'default': 3, 'increment': 1, 'note': 'Requires level 2 "Keen Eye" skill'}]

def format_keen_eye(options: dict) -> str:
    cooldown = options['cooldown_seconds']
    distance = options['zone_distance']
    max_zones = options['max_number_of_zones']
    return f'Enhanced Keen Eye ({int(cooldown)}s, {int(distance)}m, {int(max_zones)} zones)'

def process_keen_eye(options: dict) -> list[dict]:
    cooldown = float(options['cooldown_seconds'])
    zone_distance = min(int(options['zone_distance']), 9999)
    min_zones = int(options['min_number_of_zones'])
    max_zones = int(options['max_number_of_zones'])
    animal_distance = int(options['animal_distance'])
    min_animals = int(options['min_number_of_animals'])
    max_animals = int(options['max_number_of_animals'])
    return [{'sheet': 'skills_strategic', 'coordinates': 'G9', 'value': f'show_need_zone_in_range_on_map({zone_distance:>4},{min_zones:>2},{max_zones:>2})'}, {'sheet': 'skills_strategic', 'coordinates': 'I9', 'value': f'show_need_zone_in_range_on_map({zone_distance:>4},{min_zones:>2},{max_zones:>2}), show_animal_group_in_range_on_map({animal_distance:>3},{min_animals:>2},{max_animals:>2})'}, {'sheet': 'skills_strategic', 'coordinates': 'F9', 'value': cooldown}]

def render_endurance() -> list[dict]:
    return [{'name': 'Reduce Heart Rate Percent', 'min': 0, 'max': 100, 'default': 66, 'initial': 100, 'increment': 1}]

def format_endurance(options: dict) -> str:
    endurance = options['reduce_heart_rate_percent']
    return f'Enhanced Endurance ({int(endurance)}%)'

def process_endurance(options: dict) -> list[dict]:
    heart_rate_percent = round(options['reduce_heart_rate_percent'] / 100, 2)
    endurance_percent = 1 - heart_rate_percent
    heart_rate_recover = 1 + heart_rate_percent
    return [{'sheet': 'skills_active', 'coordinates': 'G11', 'value': f'heart_rate_movement_increase_multiplier({endurance_percent}), heart_rate_recovery_multiplier({heart_rate_recover})'}]

def render_startle_call() -> list[dict]:
    return [{'name': 'Cooldown', 'min': 1, 'max': 60, 'default': 30, 'initial': 1, 'increment': 1, 'note': 'seconds'}]

def format_startle_call(options: dict) -> str:
    cooldown = int(options['cooldown'])
    return f'Enhanced Startle Call ({cooldown}s)'

def process_startle_call(options: dict) -> list[dict]:
    cooldown = int(options['cooldown'])
    return [{'sheet': 'skills_active', 'coordinates': 'F17', 'value': cooldown}]

def render_improvised_blind() -> list[dict]:
    return [{'name': 'Vegetation Camoflauge Percent', 'min': 50, 'max': 900, 'default': 50, 'initial': 900, 'increment': 50}]

def format_improvised_blind(options: dict) -> str:
    camo = options['vegetation_camoflauge_percent']
    return f'Enhanced Improvised Blind ({int(camo)}%)'

def process_improvised_blind(options: dict) -> list[dict]:
    updated_value = min(1.0 + options['vegetation_camoflauge_percent'] / 100, 9.9)
    return [{'sheet': 'skills_active', 'coordinates': 'G10', 'value': f'increase_vegetation_camo({updated_value})'}]

def render_wind_prediction() -> list[dict]:
    return [{'name': 'Cooldown', 'min': 1, 'max': 999, 'default': 600, 'initial': 1, 'increment': 1, 'note': 'seconds'}]

def format_wind_prediction(options: dict) -> str:
    return f"Enhanced Wind Prediction ({options['cooldown']}s)"

def process_wind_prediction(options: dict) -> list[dict]:
    cooldown = int(options['cooldown'])
    return [{'sheet': 'skills_active', 'coordinates': 'F13', 'value': cooldown}]

def render_spotting_knowledge() -> list[dict]:
    return [{'name': 'Health', 'min': 0.0, 'max': 1.0, 'default': 0.25, 'initial': 0.0, 'increment': 0.01}, {'name': 'Score', 'min': 0.0, 'max': 1.0, 'default': 0.1, 'initial': 0.0, 'increment': 0.01}, {'name': 'Weight', 'min': 0.0, 'max': 1.0, 'default': 0.25, 'initial': 0.0, 'increment': 0.01}]

def format_spotting_knowledge(options: dict) -> str:
    health = options['health']
    score = options['score']
    weight = options['weight']
    return f'Enhanced Spotting Knowledge ({health:.2f} health, {score:.2f} score, {weight:.2f} weight)'

def process_spotting_knowledge(options: dict) -> list[dict]:
    health = options['health']
    score = options['score']
    weight = options['weight']
    return [{'sheet': 'skills_passive', 'coordinates': 'I3', 'value': f'spotting_show_health(true, {health:>4.2f}), spotting_show_advanced_awareness(true)'}, {'sheet': 'skills_passive', 'coordinates': 'K3', 'value': f'spotting_show_health(true, {health:>4.2f}), spotting_show_score(true,{score:>4.2f}), spotting_show_weight(true, {weight:>4.2f}), spotting_show_advanced_awareness(true)'}]

def render_track_knowledge() -> list[dict]:
    return [{'name': 'Health', 'min': 0.01, 'max': 1.0, 'default': 0.25, 'initial': 0.01, 'increment': 0.01}, {'name': 'Weight', 'min': 0.0, 'max': 1.0, 'default': 0.25, 'initial': 0.0, 'increment': 0.01}]

def format_track_knowledge(options: dict) -> str:
    health = options['health']
    weight = options['weight']
    return f'Enhanced Track Knowledge ({health:.2f} health, {weight:.2f} weight)'

def process_track_knowledge(options: dict) -> list[dict]:
    health = options['health']
    weight = options['weight']
    return [{'sheet': 'skills_active', 'coordinates': 'I6', 'value': f'clue_show_gender(true), clue_show_health(true, {health:>4.2}), clue_show_group_size(true)'}, {'sheet': 'skills_active', 'coordinates': 'K6', 'value': f'clue_show_gender(true), clue_show_health(true, {health:>4.2}), clue_show_color(true), clue_show_group_size(true), clue_show_weight(true, {weight:>4.2})'}]

def render_locate_tracks() -> list[dict]:
    return [{'name': 'Angle', 'min': 0.0, 'max': 90.0, 'default': 45.0, 'initial': 0.0, 'increment': 1.0}, {'name': 'Spawn Distance', 'min': 1.0, 'max': 99.0, 'default': 40.0, 'initial': 100.0, 'increment': 1, 'note': 'Meters'}, {'name': 'Despawn Distance', 'min': 1.0, 'max': 99.0, 'default': 45.0, 'initial': 100.0, 'increment': 1, 'note': 'Meters'}]

def format_locate_tracks(options: dict) -> str:
    angle = options['angle']
    spawn_distance = int(options['spawn_distance'])
    despawn_distance = int(options['despawn_distance'])
    return f'Enhanced Locate Tracks ({angle} angle, {spawn_distance}m spawn, {despawn_distance}m despawn)'

def process_locate_tracks(options: dict) -> list[dict]:
    angle = max(options['angle'], 1)
    angle_2 = max(options.get('angle_2', options['angle']), 1)
    angles = [angle, angle_2]
    cones = ['WIDE' if angle >= 90 else 'MEDIUM' if 45 < angle < 90 else 'NARROW' for angle in angles]
    cone, cone_2 = cones
    spawn_distance = min(options['spawn_distance'], 99.9)
    despawn_distance = options['despawn_distance']
    if despawn_distance <= spawn_distance:
        despawn_distance = min(spawn_distance + 5, 99.9)
    spawn_distance_2 = min(options.get('spawn_distance_2', options['spawn_distance']), 99.9)
    despawn_distance_2 = options.get('despawn_distance_2', options['despawn_distance'])
    if despawn_distance_2 <= spawn_distance_2:
        despawn_distance_2 = min(spawn_distance_2 + 5, 99.9)
    return [{'sheet': 'skills_active', 'coordinates': 'G3', 'value': f'clue_directional_cone_size({cone}, {mods2.least_sigfig(angle)})'}, {'sheet': 'skills_active', 'coordinates': 'I3', 'value': f'clue_directional_cone_size({cone}, {mods2.least_sigfig(angle)}), clue_spawn_distance({spawn_distance}, {despawn_distance})'}, {'sheet': 'skills_active', 'coordinates': 'K3', 'value': f'clue_directional_cone_size({cone_2}, {mods2.least_sigfig(angle_2)}), clue_spawn_distance({spawn_distance_2}, {despawn_distance_2})'}]

def render_whos_deer() -> list[dict]:
    return [{'name': 'Attraction Probability', 'min': 2.0, 'max': 9.9, 'default': 2.0, 'initial': 9.9, 'increment': 0.1}, {'name': 'Response Probability', 'min': 2.0, 'max': 5.0, 'default': 2.0, 'initial': 2.0, 'increment': 0.1}]

def format_whos_deer(options: dict) -> str:
    attraction_probability = options['attraction_probability']
    response_probability = options['response_probability']
    return f"Enhanced Who's Deer ({attraction_probability:.2f} attraction, {response_probability:.2f} response)"

def process_whos_deer(options: dict) -> list[dict]:
    attraction_probability = options['attraction_probability']
    response_probability = options['response_probability']
    return [{'sheet': 'skills_passive', 'coordinates': 'G7', 'value': f'caller_attraction_probability({attraction_probability:<3.1f})'}, {'sheet': 'skills_passive', 'coordinates': 'I7', 'value': f'caller_attraction_probability({attraction_probability:<3.1f}), caller_response_probability(ALL, {response_probability:<3.1f})'}]

def render_hill_caller() -> list[dict]:
    return [{'name': 'Attraction Range', 'min': 100, 'max': 1000, 'default': 100, 'initial': 1000, 'increment': 50, 'note': 'Meters'}]

def format_hill_caller(options: dict) -> str:
    attraction_range = options['attraction_range']
    return f'Enhanced Hill Caller ({int(attraction_range)}m range)'

def process_hill_caller(options: dict) -> list[dict]:
    attraction_range = min(options['attraction_range'], 999.9)
    return [{'sheet': 'skills_passive', 'coordinates': 'G16', 'value': f'increase_caller_item_range_at_lookout_tower({attraction_range:>4.1f})'}]

def render_hardened() -> list[dict]:
    return [{'name': 'Health', 'min': 50, 'max': 10000, 'default': 1150, 'initial': 10000, 'increment': 50}]

def format_hardened(options: dict) -> str:
    return f"Enhanced Hardened ({int(options['health'])} HP)"

def process_hardened(options: dict) -> list[dict]:
    health = min(options['health'], 9999.9)
    return [{'sheet': 'skills_strategic', 'coordinates': 'G8', 'value': f'set_player_max_health({health})'}]

def render_weather_prediction() -> list[dict]:
    return [{'name': 'Cooldown', 'min': 1, 'max': 999, 'default': 600, 'initial': 1, 'increment': 1, 'note': 'seconds'}]

def format_weather_prediction(options: dict) -> str:
    return f"Enhanced Weather Prediction {options['cooldown']}s)"

def process_weather_prediction(options: dict) -> list[dict]:
    cooldown = int(options['cooldown'])
    return [{'sheet': 'skills_active', 'coordinates': 'F8', 'value': cooldown}]

def render_im_only_happy_when_it_rains() -> list[dict]:
    return [{'name': 'Visibility', 'min': 0.0, 'max': 1.0, 'default': 0.9, 'initial': 1.0, 'increment': 0.1}, {'name': 'Hearing', 'min': 0.0, 'max': 1.0, 'default': 1.0, 'initial': 1.0, 'increment': 0.1}, {'name': 'Scent', 'min': 0.0, 'max': 1.0, 'default': 1.0, 'initial': 1.0, 'increment': 0.1}]

def format_im_only_happy_when_it_rains(options: dict) -> str:
    visibility = options['visibility']
    hearing = options['hearing']
    scent = options['scent']
    return f"Enhanced I'm Only Happy When It Rains ({visibility} vision, {hearing} hearing, {scent} scent)"

def process_im_only_happy_when_it_rains(options: dict) -> list[dict]:
    visibility = options['visibility']
    hearing = options['hearing']
    scent = options['scent']
    return [{'sheet': 'skills_active', 'coordinates': 'G4', 'value': f'weather_animal_senses_multiplier(FOG, {visibility:<3.1f}, {hearing:<3.1f}, {scent:<3.1f})'}, {'sheet': 'skills_active', 'coordinates': 'I4', 'value': f'weather_animal_senses_multiplier(FOG, {visibility:<3.1f}, {hearing:<3.1f}, {scent:<3.1f}), weather_animal_senses_multiplier(RAIN, {visibility:<3.1f}, {hearing:<3.1f}, {scent:<3.1f})'}]

def render_innate_triangulation() -> list[dict]:
    return [{'name': 'Indicator Accuracy', 'min': 1, 'max': 99, 'default': 80, 'initial': 99, 'increment': 1}]

def format_innate_triangulation(options: dict) -> str:
    indicator_accuracy = int(options['indicator_accuracy'])
    return f'Enhanced Innate Triangulation ({indicator_accuracy}% accuracy)'

def process_innate_triangulation(options: dict) -> list[dict]:
    indicator_accuracy = int(options['indicator_accuracy'])
    return [{'sheet': 'skills_active', 'coordinates': 'G12', 'value': f'audio_clue_accuracy({indicator_accuracy})'}, {'sheet': 'skills_active', 'coordinates': 'I12', 'value': f'audio_clue_accuracy({indicator_accuracy})'}]

def render_scent_tinkerer() -> list[dict]:
    return [{'name': 'Uses', 'min': 10.0, 'max': 99.0, 'default': 10.0, 'initial': 99.0, 'increment': 1.0, 'note': 'percent'}, {'name': 'Duration', 'min': 300.0, 'max': 999.0, 'default': 300.0, 'initial': 999.0, 'increment': 1.0, 'note': 'seconds'}, {'name': 'Range', 'min': 50.0, 'max': 99.0, 'default': 50.0, 'initial': 99.0, 'increment': 1.0, 'note': 'meters'}, {'name': 'Attraction', 'min': 50.0, 'max': 99.0, 'default': 50.0, 'initial': 99.0, 'increment': 1.0, 'note': 'percent'}]

def format_scent_tinkerer(options: dict) -> str:
    uses = options['uses']
    duration = options['duration']
    range = options['range']
    attraction = options['attraction']
    return f'Enhanced Scent Tinkerer ({int(uses)}% uses, {int(duration)}s duration, {int(range)}m range, {int(attraction)}% attraction)'

def process_scent_tinkerer(options: dict) -> list[dict]:
    uses = options['uses']
    duration = options['duration']
    range = options['range']
    attraction = options['attraction']
    return [{'sheet': 'skills_passive', 'coordinates': 'G4', 'value': f'increase_scent_item_uses({uses:>4.1f})'}, {'sheet': 'skills_passive', 'coordinates': 'I4', 'value': f'increase_scent_item_uses({uses:>4.1f}), increase_scent_item_duration({duration:>5.1f})'}, {'sheet': 'skills_passive', 'coordinates': 'K4', 'value': f'increase_scent_item_uses({uses:>4.1f}), increase_scent_item_duration({duration:>5.1f}), increase_scent_item_range({range:>4.1f})'}, {'sheet': 'skills_passive', 'coordinates': 'M4', 'value': f'increase_scent_item_uses({uses:>4.1f}), increase_scent_item_duration({duration:>5.1f}), increase_scent_item_range({range:>4.1f}), increase_scent_item_attraction_chance({attraction:>4.1f})'}]

def render_tag() -> list[dict]:
    return [{'name': 'Duration', 'min': 2.0, 'max': 999.0, 'default': 2.0, 'initial': 999.0, 'increment': 1.0, 'note': 'Seconds'}, {'name': 'Spottable', 'min': 3.0, 'max': 99.0, 'default': 3.0, 'initial': 99.0, 'increment': 1.0, 'note': 'Level 2 "Tag" skill unlocks the ability to spot multiple animals.'}, {'name': 'Extra spots at level 1', 'style': 'boolean', 'default': False, 'initial': False, 'note': 'Enable spotting mutliple animals with level 1 "Tag" skill.'}]

def format_tag(options: dict) -> str:
    duration = int(options['duration'])
    spottable = int(options['spottable'])
    extra_spots_text = f', extra spots at level 1' if options['extra_spots_at_level_1'] else ''
    return f'Enhanced Tag ({int(duration)}s duration, {int(spottable)} spottable{extra_spots_text})'

def process_tag(options: dict) -> list[dict]:
    duration = int(options['duration'])
    duration_2 = int(options.get('duration_2', options['duration']))
    if bool(options['extra_spots_at_level_1']):
        spottable = int(options['spottable'])
    else:
        spottable = 1
    spottable_2 = int(options.get('spottable_2', options['spottable']))
    return [{'sheet': 'skills_passive', 'coordinates': 'G9', 'value': f'tag({duration},{spottable})'}, {'sheet': 'skills_passive', 'coordinates': 'I9', 'value': f'tag({duration_2},{spottable_2})'}]

def render_the_more_the_merrier() -> list[dict]:
    return [{'name': 'Reward Multiplier', 'min': 5.0, 'max': 99.0, 'default': 5.0, 'initial': 99.0, 'increment': 1.0}]

def format_the_more_the_merrier(options: dict) -> str:
    reward_multiplier = int(options['reward_multiplier'])
    return f'Enhanced The More the Merrier ({int(reward_multiplier)}x)'

def process_the_more_the_merrier(options: dict) -> list[dict]:
    reward_multiplier = int(options['reward_multiplier'])
    return [{'sheet': 'skills_passive', 'coordinates': 'G11', 'value': f'mission_reward_modifier(reward_mission_cash_small,{reward_multiplier:<2}),\nmission_reward_modifier(reward_mission_cash_medium,{reward_multiplier:<2}),\nmission_reward_modifier(reward_mission_cash_large,{reward_multiplier:<2})'}]

def render_ranger() -> list[dict]:
    return [{'name': 'Accuracy', 'min': 0.0, 'max': 1.0, 'default': 0.05, 'initial': 0.0, 'increment': 0.01}]

def format_ranger(options: dict) -> str:
    accuracy = options['accuracy']
    return f'Enhanced Ranger ({accuracy:.2f} accuracy)'

def process_ranger(options: dict) -> list[dict]:
    return [{'sheet': 'perks_bows', 'coordinates': 'G3', 'value': f"range_finder({options['accuracy']:<4.2f})"}]

def render_fast_shouldering() -> list[dict]:
    return [{'name': 'Speed Multiplier', 'min': 0.0, 'max': 10.0, 'default': 1.25, 'initial': 10.0, 'increment': 0.25}]

def format_fast_shouldering(options: dict) -> str:
    speed_multiplier = options['speed_multiplier']
    return f'Enhanced Fast Shouldering ({speed_multiplier}x)'

def process_fast_shouldering(options: dict) -> list[dict]:
    speed_multiplier = options['speed_multiplier']
    speed_multiplier_2 = options.get('speed_multiplier_2', options['speed_multiplier'])
    return [{'sheet': 'perks_shotguns', 'coordinates': 'G4', 'value': f'in_out_aim_speed(weapon_category_handguns, {speed_multiplier}\n,weapon_category_rifles, {speed_multiplier}\n,weapon_category_bows, {speed_multiplier}\n,weapon_category_shotguns, {speed_multiplier})'}, {'sheet': 'perks_shotguns', 'coordinates': 'I4', 'value': f'in_out_aim_speed(weapon_category_handguns, {speed_multiplier_2}\n,weapon_category_rifles, {speed_multiplier_2}\n,weapon_category_bows, {speed_multiplier_2}\n,weapon_category_shotguns, {speed_multiplier_2})'}]

def render_focused_shot() -> list[dict]:
    return [{'name': 'Ease In', 'min': 0.0, 'max': 9.9, 'default': 1.5, 'initial': 9.9, 'increment': 0.1}, {'name': 'Ease Out', 'min': 0.0, 'max': 9.9, 'default': 4.5, 'initial': 9.9, 'increment': 0.1}, {'name': 'FOV Multiplier', 'min': 0.0, 'max': 1.0, 'default': 0.7, 'initial': 0.7, 'increment': 0.1}]

def format_focused_shot(options: dict) -> str:
    ease_in = options['ease_in']
    ease_out = options['ease_out']
    fov_multiplier = options['fov_multiplier']
    return f'Enhanced Focused Shot ({ease_in} in, {ease_out} out, {fov_multiplier} FOV)'

def process_focused_shot(options: dict) -> list[dict]:
    ease_in = options['ease_in']
    ease_out = options['ease_out']
    fov_multiplier = options['fov_multiplier']
    return [{'sheet': 'perks_rifles', 'coordinates': 'G3', 'value': f'hold_breath_zoom({ease_in:<3.1f}, {ease_out:<3.1f}, {fov_multiplier:<3.1f})'}]

def render_breath_control() -> list[dict]:
    return [{'name': 'Heart Rate Multiplier', 'min': 0.0, 'max': 0.096, 'default': 0.096, 'initial': 0.0, 'increment': 0.001}, {'name': 'Hold Breath Multiplier', 'min': 0.0, 'max': 0.5, 'default': 0.5, 'initial': 0.0, 'increment': 0.1}, {'name': 'Wobble Multiplier', 'min': 0.0, 'max': 0.66, 'default': 0.66, 'initial': 0.0, 'increment': 0.01}]

def format_breath_control(options: dict) -> str:
    heart_rate_multiplier = options['heart_rate_multiplier']
    hold_breath_multiplier = options['hold_breath_multiplier']
    wobble_multiplier = options['wobble_multiplier']
    return f'Enhanced Breath Control ({heart_rate_multiplier} heart, {hold_breath_multiplier} breath, {wobble_multiplier} wobble)'

def process_breath_control(options: dict) -> list[dict]:
    heart_rate_multiplier = options['heart_rate_multiplier']
    hold_breath_multiplier = options['hold_breath_multiplier']
    wobble_multiplier = options['wobble_multiplier']
    return [{'sheet': 'perks_rifles', 'coordinates': 'G5', 'value': f'breath_out_heart_rate_gain_multiplier({heart_rate_multiplier:>5.3f})'}, {'sheet': 'perks_rifles', 'coordinates': 'I5', 'value': f'breath_out_heart_rate_gain_multiplier({heart_rate_multiplier:>5.3f}), hold_breath_duration_multiplier({hold_breath_multiplier:>3.1f})'}, {'sheet': 'perks_rifles', 'coordinates': 'K5', 'value': f'breath_out_heart_rate_gain_multiplier({heart_rate_multiplier:>5.3f}), hold_breath_duration_multiplier({hold_breath_multiplier:>3.1f}), hold_breath_wobble_multiplier({wobble_multiplier:>4.2f})'}]

def render_steady_hands() -> list[dict]:
    return [{'name': 'Wobble Multiplier', 'min': 0.0, 'max': 0.8, 'default': 0.8, 'initial': 0.0, 'increment': 0.1}]

def format_steady_hands(options: dict) -> str:
    wobble_multiplier = options['wobble_multiplier']
    return f'Enhanced Steady Hands ({wobble_multiplier} wobble)'

def process_steady_hands(options: dict) -> list[dict]:
    wobble_multiplier = options['wobble_multiplier']
    return [{'sheet': 'perks_rifles', 'coordinates': 'G4', 'value': f'base_wobble({wobble_multiplier:<3.1f})'}, {'sheet': 'perks_rifles', 'coordinates': 'I4', 'value': f'base_wobble({wobble_multiplier:<3.1f})'}]

def render_windage() -> list[dict]:
    return [{'name': 'Cooldown', 'min': 1, 'max': 60, 'default': 5, 'initial': 1, 'increment': 1}]

def format_windage(options: dict) -> str:
    cooldown = int(options['cooldown'])
    return f'Enhanced Windage ({cooldown}s)'

def process_windage(options: dict) -> list[dict]:
    cooldown = int(options['cooldown'])
    return [{'sheet': 'perks_bows', 'coordinates': 'F5', 'value': cooldown}]

def render_survival_instinct() -> list[dict]:
    return [{'name': 'Duration', 'min': 15.0, 'max': 99.0, 'default': 15.0, 'initial': 99.0, 'increment': 1.0, 'note': 'seconds'}, {'name': 'Damage Reduction', 'min': 0.0, 'max': 0.5, 'default': 0.5, 'initial': 0.0, 'increment': 0.1, 'note': 'smaller is better'}]

def format_survival_instinct(options: dict) -> str:
    duration = options['duration']
    damage_reduction = options['damage_reduction']
    return f'Enhanced Survival Instinct ({int(duration)}s duration, {damage_reduction} damage)'

def process_survival_instinct(options: dict) -> list[dict]:
    duration = options['duration']
    damage_reduction = options['damage_reduction']
    return [{'sheet': 'perks_handguns', 'coordinates': 'G6', 'value': f'hurt_animals_damage_less({duration:<4.1f},{damage_reduction:<3.1f})'}]

def render_lightning_hands() -> list[dict]:
    return [{'name': 'Reload Speed Modifier', 'min': 1.0, 'max': 9.0, 'default': 1.0, 'initial': 1.0, 'increment': 1.0}]

def format_lightning_hands(options: dict) -> str:
    reload_speed_modifier = int(options.get('reload_speed_modifier', options.get('reload_speed_multiplier_1', 1.0)))
    return f'Enhanced Lightning Hands ({reload_speed_modifier}x)'

def process_lightning_hands(options: dict) -> list[dict]:
    reload_speed_modifier = options.get('reload_speed_modifier', options.get('reload_speed_multiplier_1', 1.0))
    return [{'sheet': 'perks_handguns', 'coordinates': 'G7', 'value': f'reload_speed_gun({int(reload_speed_modifier)})'}, {'sheet': 'perks_handguns', 'coordinates': 'I7', 'value': f'reload_speed_gun({int(reload_speed_modifier)})'}, {'sheet': 'perks_handguns', 'coordinates': 'K7', 'value': f'reload_speed_gun({int(reload_speed_modifier)})'}]

def render_quick_draw() -> list[dict]:
    return [{'name': 'Speed Multiplier', 'min': 1.5, 'max': 99.0, 'default': 1.5, 'initial': 99.0, 'increment': 0.5}, {'name': 'Accuracy Multiplier', 'min': 0.0, 'max': 1.0, 'default': 1.0, 'initial': 0.0, 'increment': 0.01}]

def format_quick_draw(options: dict) -> str:
    speed_multiplier = options['speed_multiplier']
    accuracy_multiplier = options['accuracy_multiplier']
    return f'Enhanced Quick Draw ({speed_multiplier}x speed, {accuracy_multiplier}x accuracy)'

def process_quick_draw(options: dict) -> list[dict]:
    speed_multiplier = options['speed_multiplier']
    speed = f'{speed_multiplier:>4.1f}'
    accuracy_multiplier = options['accuracy_multiplier']
    accuracy = f'{accuracy_multiplier:>3.2f}'
    return [{'sheet': 'perks_handguns', 'coordinates': 'G8', 'value': f'quickshot_speed_scatter(weapon_category_handguns, {speed},{accuracy}\n,weapon_category_rifles, {speed},{accuracy}\n,weapon_category_bows,{speed},{accuracy}\n,weapon_category_shotguns, {speed},{accuracy})'}, {'sheet': 'perks_handguns', 'coordinates': 'I8', 'value': f'quickshot_speed_scatter(weapon_category_handguns,{speed},{accuracy}\n,weapon_category_rifles,{speed},{accuracy}\n,weapon_category_bows,{speed},{accuracy}\n,weapon_category_shotguns,{speed}, {accuracy})'}, {'sheet': 'perks_handguns', 'coordinates': 'K8', 'value': f'quickshot_speed_scatter(weapon_category_handguns,{speed},{accuracy}\n,weapon_category_rifles,{speed},{accuracy}\n,weapon_category_bows,{speed},{accuracy}\n,weapon_category_shotguns,{speed}, {accuracy})'}]

def render_quick_feet() -> list[dict]:
    return [{'name': 'Steady', 'min': 2.5, 'max': 9.9, 'default': 2.5, 'initial': 9.9, 'increment': 0.1}]

def format_quick_feet(options: dict) -> str:
    steady = options['steady']
    return f'Enhanced Quick Feet ({steady} steady)'

def process_quick_feet(options: dict) -> list[dict]:
    steady = options['steady']
    steady = f'{steady:>3.1f}'
    return [{'sheet': 'perks_handguns', 'coordinates': 'G3', 'value': f'stance_transition_ended_unsteady_time(weapon_category_handguns,0.0,{steady})'}, {'sheet': 'perks_handguns', 'coordinates': 'I3', 'value': f'stance_transition_ended_unsteady_time(weapon_category_handguns,0.0,{steady})'}]

def render_body_control() -> list[dict]:
    return [{'name': 'Speed Multiplier', 'min': 2.0, 'max': 9.9, 'default': 2.0, 'initial': 9.9, 'increment': 0.1}]

def format_body_control(options: dict) -> str:
    speed_multiplier = options['speed_multiplier']
    return f'Enhanced Body Control ({speed_multiplier}x speed)'

def process_body_control(options: dict) -> list[dict]:
    speed_multiplier = options['speed_multiplier']
    speed = f'{speed_multiplier:>3.1f}'
    return [{'sheet': 'perks_shotguns', 'coordinates': 'G6', 'value': f'stable_after_rotation({speed})'}, {'sheet': 'perks_shotguns', 'coordinates': 'I6', 'value': f'stable_after_rotation({speed})'}]

def render_both_eyes_open() -> list[dict]:
    return [{'name': 'Blur Start', 'min': 0.3, 'max': 9.9, 'default': 0.3, 'initial': 9.9, 'increment': 0.1}, {'name': 'Blur Amount', 'min': 0.0, 'max': 0.001, 'default': 0.001, 'initial': 0.0, 'increment': 0.001}]

def format_both_eyes_open(options: dict) -> str:
    blur_start = options['blur_start']
    blur_amount = options['blur_amount']
    return f'Enhanced Both Eyes Open ({blur_start} start, {blur_amount} amount)'

def process_both_eyes_open(options: dict) -> list[dict]:
    blur_start = options['blur_start']
    start = f'{blur_start:>3.1f}'
    blur_amount = options['blur_amount']
    amount = f'{blur_amount:>5.3f}'
    return [{'sheet': 'perks_shotguns', 'coordinates': 'G2', 'value': f'set_iron_sight_blur({start},{amount})'}, {'sheet': 'perks_shotguns', 'coordinates': 'I2', 'value': f'set_iron_sight_blur({start}, {amount})'}]

def render_recoil_management() -> list[dict]:
    return [{'name': 'Recoil', 'min': 0.0, 'max': 0.8, 'default': 0.4, 'initial': 0.0, 'increment': 0.1, 'note': 'Lower is better'}, {'name': 'Speed', 'min': 1.2, 'max': 9.9, 'default': 1.6, 'initial': 9.9, 'increment': 0.1, 'note': 'Higher is better'}]

def format_recoil_management(options: dict) -> str:
    recoil = options['recoil']
    speed = options['speed']
    return f'Enhanced Recoil Management ({recoil} recoil, {speed} speed)'

def process_recoil_management(options: dict) -> list[dict]:
    recoil = options['recoil']
    speed = options['speed']
    recoil_2 = options.get('recoil_2', options['recoil'])
    speed_2 = options.get('speed_2', options['speed'])
    recoil_3 = options.get('recoil_3', options['recoil'])
    speed_3 = options.get('speed_3', options['speed'])
    return [{'sheet': 'perks_shotguns', 'coordinates': 'G8', 'value': f'less_recoil({recoil}, {speed})'}, {'sheet': 'perks_shotguns', 'coordinates': 'I8', 'value': f'less_recoil({recoil_2}, {speed_2})'}, {'sheet': 'perks_shotguns', 'coordinates': 'K8', 'value': f'less_recoil({recoil_3}, {speed_3})'}]

def render_tracershot() -> list[dict]:
    return [{'name': 'Tracer Duration', 'min': 8.0, 'max': 9.9, 'default': 8.0, 'initial': 9.9, 'increment': 0.1}, {'name': 'Skill Time', 'min': 6.0, 'max': 9.9, 'default': 6.0, 'initial': 9.9, 'increment': 0.1}]

def format_tracershot(options: dict) -> str:
    tracer_duration = options['tracer_duration']
    skill_time = options['skill_time']
    return f'Enhanced Tracershot ({tracer_duration}s tracer, {skill_time}s skill)'

def process_tracershot(options: dict) -> list[dict]:
    tracer_duration = options['tracer_duration']
    skill_time = options['skill_time']
    return [{'sheet': 'perks_shotguns', 'coordinates': 'G5', 'value': f'tracershot({tracer_duration:<3.1f},{skill_time:<3.1f})'}]

def render_increased_confidence() -> list[dict]:
    return [{'name': 'Accuracy', 'min': 0.0, 'max': 1.0, 'default': 1.0, 'initial': 0.0, 'increment': 0.1}]

def format_increased_confidence(options: dict) -> str:
    accuracy = options['accuracy']
    return f'Enhanced Increased Confidence ({accuracy} accuracy)'

def process_increased_confidence(options: dict) -> list[dict]:
    accuracy = options['accuracy']
    accuracy = f'{accuracy:>3.1f}'
    return [{'sheet': 'perks_bows', 'coordinates': 'G4', 'value': f'modify_bow_scatter({accuracy})'}, {'sheet': 'perks_bows', 'coordinates': 'I4', 'value': f'modify_bow_scatter({accuracy})'}]

def render_full_draw() -> list[dict]:
    return [{'name': 'Wobble Start', 'min': 32.0, 'max': 99.0, 'default': 32.0, 'initial': 99.0, 'increment': 1.0}, {'name': 'Wobble Multiplier', 'min': 0.0, 'max': 10.0, 'default': 10.0, 'initial': 0.0, 'increment': 1.0}, {'name': 'Hold Duration', 'min': 42.0, 'max': 999.0, 'default': 42.0, 'initial': 999.0, 'increment': 1.0, 'note': 'seconds'}]

def format_full_draw(options: dict) -> str:
    wobble_start = options['wobble_start']
    wobble_multiplier = options['wobble_multiplier']
    hold_duration = options['hold_duration']
    return f'Enhanced Full Draw ({wobble_start} start, {wobble_multiplier}x, {hold_duration}s duration)'

def process_full_draw(options: dict) -> list[dict]:
    wobble_start = options['wobble_start']
    wobble_multiplier = options['wobble_multiplier']
    hold_duration = options['hold_duration']
    start = f'{wobble_start:>4.1f}'
    multiplier = f'{wobble_multiplier:>4.1f}'
    hold = f'{hold_duration:>5.1f}'
    return [{'sheet': 'perks_bows', 'coordinates': 'G2', 'value': f'set_bow_hold_time({start}, {multiplier},{hold})'}, {'sheet': 'perks_bows', 'coordinates': 'I2', 'value': f'set_bow_hold_time({start}, {multiplier},{hold})'}, {'sheet': 'perks_bows', 'coordinates': 'K2', 'value': f'set_bow_hold_time({start}, {multiplier},{hold})'}]

def render_move_n_shoot() -> list[dict]:
    return [{'name': 'Steady Multiplier', 'min': 1.0, 'max': 9.0, 'default': 3.0, 'initial': 1.0, 'increment': 1.0}]

def format_move_n_shoot(options: dict) -> str:
    steady_multiplier = int(options['steady_multiplier'])
    return f'Enhanced Move n Shoot ({steady_multiplier}x steady)'

def process_move_n_shoot(options: dict) -> list[dict]:
    steady_multiplier = int(options['steady_multiplier'])
    return [{'sheet': 'perks_bows', 'coordinates': 'G6', 'value': f'shoot_and_move({steady_multiplier})'}]

def render_pumping_iron() -> list[dict]:
    return [{'name': 'Draw Length', 'min': 1.0, 'max': 9.9, 'default': 1.0, 'initial': 9.9, 'increment': 0.1}]

def format_pumping_iron(options: dict) -> str:
    draw_length = options['draw_length']
    return f'Enhanced Pumping Iron ({draw_length} draw length)'

def process_pumping_iron(options: dict) -> list[dict]:
    draw_length = options['draw_length']
    draw = f'{draw_length:>3.1f}'
    return [{'sheet': 'perks_bows', 'coordinates': 'G9', 'value': f'ammunition_item_total_muzzle_energy_multiplier(equipment_ammo_jp_bow_arrow_300gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_jp_bow_tracer_arrow_300gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_arrow_420gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_tracer_arrow_420gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_arrow_600gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_tracer_arrow_600gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_arrow_350gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_tracer_arrow_350gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_arrow_540gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_tracer_arrow_540gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_arrow_700gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_tracer_arrow_700gr_01, {draw})'}, {'sheet': 'perks_bows', 'coordinates': 'I9', 'value': f'ammunition_item_total_muzzle_energy_multiplier(equipment_ammo_jp_bow_arrow_300gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_jp_bow_tracer_arrow_300gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_arrow_420gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_tracer_arrow_420gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_arrow_600gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_bow_tracer_arrow_600gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_arrow_350gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_tracer_arrow_350gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_arrow_540gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_tracer_arrow_540gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_arrow_700gr_01, {draw}),\nammunition_item_total_muzzle_energy_multiplier(equipment_ammo_bh_longbow_tracer_arrow_700gr_01, {draw})'}]

def render_recycle() -> list[dict]:
    return [{'name': 'Break Chance', 'min': 0.0, 'max': 25.0, 'default': 25.0, 'initial': 0.0, 'increment': 1.0}]

def format_recycle(options: dict) -> str:
    break_chance = int(options['break_chance'])
    return f'Enhanced Recycle ({break_chance}% break chance)'

def process_recycle(options: dict) -> list[dict]:
    break_chance = options['break_chance']
    chance = f'{break_chance:>4.1f}'
    return [{'sheet': 'perks_bows', 'coordinates': 'G7', 'value': f'enable_arrow_retrieval(true), set_arrow_break_on_impact_probability({chance})'}, {'sheet': 'perks_bows', 'coordinates': 'I7', 'value': f'enable_arrow_retrieval(true), set_arrow_break_on_impact_probability({chance})'}]

def format_skill_tier_cost(options: dict) -> str:
    text = 'Reduce' if options['reduce_skill_tier_cost'] else 'Load Default'
    return f'Modify Skills: {text} Skill Tier Cost'

def process_skill_tier_cost(options: dict) -> list[dict]:
    updates = []
    if not options['reduce_skill_tier_cost']:
        return updates
    skill_tier3_cells = ['B6', 'B7', 'B8']
    skill_tier4_cells = ['B9', 'B10', 'B11']
    skill_tier5_cells = ['B12', 'B13', 'B14']
    updates.extend([{'sheet': 'skills_active', 'coordinates': coordinates, 'value': 2} for coordinates in skill_tier3_cells])
    updates.extend([{'sheet': 'skills_active', 'coordinates': coordinates, 'value': 3} for coordinates in skill_tier4_cells])
    updates.extend([{'sheet': 'skills_active', 'coordinates': coordinates, 'value': 4} for coordinates in skill_tier5_cells])
    updates.extend([{'sheet': 'skills_passive', 'coordinates': coordinates, 'value': 2} for coordinates in skill_tier3_cells])
    updates.extend([{'sheet': 'skills_passive', 'coordinates': coordinates, 'value': 3} for coordinates in skill_tier4_cells])
    updates.extend([{'sheet': 'skills_passive', 'coordinates': coordinates, 'value': 4} for coordinates in skill_tier5_cells])
    for update in updates:
        update['allow_new_data'] = True
    return updates
SKILLS = {'Stalker': ['Endurance', 'Hardened', 'IOHWIR', 'Improvised Blind', 'Innate Triangulation', 'Locate Tracks', 'Soft Feet', 'Track Knowledge', 'Startle Call'], 'Ambusher': ['Haggle', 'Hill Caller', 'Impact Resistance', 'Keen Eye', 'Pack Mule', 'Scent Tinkerer', 'Spotting Knowledge', 'Tag', 'The More the Merrier', 'Whos Deer']}
PERKS = {'Rifles': ['Breath Control', 'Focused Shot', 'Steady Hands', 'Windage'], 'Handguns': ['Quick Draw', 'Quick Feet', 'Ranger', 'Survival Instinct'], 'Shotguns': ['Body Control', 'Both Eyes Open', 'Fast Shouldering', 'Recoil Management', 'Tracershot'], 'Archery': ['Increased Confidence', 'Full Draw', 'Move n Shoot', 'Pumping Iron', 'Recycle']}
DESCRIPTIONS = {'Locate Tracks': 'The directional tracking cone becomes more accurate and narrower. Increases the distance at which tracks are visible and highlighted.', 'Track Knowledge': "Reveals information about an animal's gender, weight, and health.", 'Innate Triangulation': 'Decreases the size of the animal vocalization indicator.', 'IOHWIR': "I'm Only Happy When It Rains: Decreases your visibility in foggy and rainy weather.", 'Soft Feet': 'Reduces the noise generated when moving through foilage, such as grass and leaves, and larger vegetation, such as bushed and shrubs.', 'Improvised Blind': 'Further decreases your visibility when inside large bushes and shrubs.', 'Hardened': 'Increases your health.', 'Endurance': 'Increase your endurance so that your heart rate rises slower when moving and falls faster when idle.', 'Startle Call': 'Make a noise to startle nearby animals, causing them to freeze temporarily before fleeing. Higher difficulty animals will flee faster.', 'Scent Tinkerer': 'Increases scent usage, duration, range, and attraction.', 'Spotting Knowledge': 'Shows the health, rating, and weight of the spotted animal.', 'Tag': 'Increases the duration and max number of highlighted animals.', 'Keen Eye': 'Reveals need zones and animal groups near the lookout point.', 'Whos Deer': 'Attracts species not normally attracted to the caller and can cause a vocalization response.', 'Hill Caller': 'Increases the attraction range of all callers when used near a lookout point or inside an elevated structure like a tree stand or tripod.', 'The More the Merrier': 'Increases the cash reward from completing any mission.', 'Impact Resistance': 'Reduces the damage taken from falling.', 'Pack Mule': 'Increases the base carry capacity.', 'Haggle': 'Reduces the cost of all items in the outpost store.', 'Breath Control': 'Steadies a weapon while in aim mode.', 'Focused Shot': 'Holding your breath increases zoom when using rifles with iron, red dot, and holographic sights.', 'Steady Hands': 'Decreased wobble when in aim mode using any weapon.', 'Windage': 'Gauge wind direction and speed when in aim mode.', 'Quick Feet': 'Recover a steady aim faster after changing stances when using handguns.', 'Ranger': 'Increases accuracy when guaging distance of spotted animals.', 'Lightning Hands': 'Decreased reload time of all weapons.', 'Survival Instinct': 'Damage from animal attacks is reduced for a short duration after landing a shot on an aggressive animal.', 'Quick Draw': 'Increases the speed and accuracy of hipshots using any weapon except bows and crossbows.', 'Both Eyes Open': 'Decrease edge blur when using shotguns with iron, red dot, and holographic sights.', 'Fast Shouldering': 'Increase the speed of entering and exiting aim mode using any weapon as well as the speed of switching weapons.', 'Tracershot': 'Ability to trigger a tracer shot when firing shotguns. Pellets will leave behind smoke trails indicating the spread of the bullet.', 'Body Control': 'Weapon sights align faster after rotating with any weapon.', 'Recoil Management': 'Less recoil when firing any weapon and able to fire a follow-up shot sooner.', 'Full Draw': 'Increases the time an arrow can be drawn in aim mode before fatigue sets in.', 'Move n Shoot': 'Decreased wobble while moving in aim mode using any weapon.', 'Increased Confidence': 'Increases accuracy of all bows when shooting from the hip.', 'Recycle': 'Unlocks the ability to retrieve fired arrows and bolts.', 'Pumping Iron': 'Increased arm strength means more draw length. Increases the kinetic energey of all bows which in turn means more damage, penetration, and speed using the same arrows.'}
NOTES = {'Track Knowledge': 'Smaller values = more accurate information', 'Spotting Knowledge': 'Smaller values = more accurate information', 'Breath Control': 'Smaller values = better', 'Steady Hands': 'Smaller value = better', 'Ranger': 'Smaller value = more accurate information', 'Increased Confidence': 'Smaller value = better', 'Move n Shoot': 'Smaller value = better', 'Recycle': 'Smaller value = better'}
_SHORTHANDS = {'IOHWIR': 'Im Only Happy When It Rains'}
SHORTHANDS_MAP = {**_SHORTHANDS, **{v: k for k, v in _SHORTHANDS.items()}}

def format_shorthand(skill: str) -> str:
    return SHORTHANDS_MAP.get(skill, skill)

def format_options(options: dict) -> str:
    funcs = globals()
    func_name = f"format_{options['key']}"
    if func_name in funcs:
        return funcs[func_name](options)
    return f"Modify {options['name']}"