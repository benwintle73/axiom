for n, i in (('L_avSearch', 12600), ('L_plSearch', 5900)):
    k = [a for a in ACT.get_all_level_actors() if a.get_actor_label() == n][0].spot_light_component; print(n, k.intensity, '->', i); k.set_intensity(i)
print(LV.save_current_level(), 'SEARCH DONE')
