[ACT.destroy_actor(a) for a in actors('B_')]
bot('sentinel', -1.4, -31, 4); bot('hunter', 4.6, -32, -10); bot('scout', -5.2, -33, 0, 2.2); bot('sentinel', 1.4, -110, 0); bot('sentinel', 5.4, -115, -12); bot('hunter', -3.4, -111, 12); bot('sentinel', -7.5, -117, 16)
rain((1.6, 1.6, -23.6))
[fx(l['id'], (l['p'][0], max(.3, l['p'][1] - 2.3), l['p'][2]), 1.35) for l in FIRES if l['zone'] == 'avenue' and l['id'] in ('avFireC', 'avFireD', 'avShop')]
look('avenue', (3.2, 1.7, 14.5), 12, 6, 72); look('north', (1.6, 1.6, -23.6), 0, 5, 66)
snap('north avenue plaza', 14)
