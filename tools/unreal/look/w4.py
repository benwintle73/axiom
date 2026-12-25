for a in actors('L_'):
    l = LT[a.get_actor_label()]
    if l['zone'] in ('metro', 'platform') and l['type'] != 'moon': lc(a).set_intensity(l.get('I', 40) * (2.2 if l['zone'] == 'platform' else 4))
eye('platform', -223, -191, 2.4)
look('platform', (1.6, 1.7, -219), 180, 2, 76); look('platform2', (2.6, 1.7, -197), 0, 2, 76); look('avenue', (0, 1.7, 22), 0, 5, 72); look('avenue2', (-1, 1.7, 8), 0, 5, 72); snap('platform platform2 avenue avenue2 north', 12)
