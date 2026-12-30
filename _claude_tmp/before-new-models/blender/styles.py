"""What make.py cannot know from the drawing: which casting stands on the bars, hammered or twisted steel, the stone around it.
Each entry follows one photo of the shop's work. mm; see make.py for the ironwork keys and masonry.py for the wall styles."""
PLASTER = {'kind': 'plain'}
STYLE = {
    # ---- fences
    'f-classic': dict(tip='spear', tipR=11, patchy=.03),
    'f-arch': dict(tip='leaf', tipR=11, masonry=dict(cap=dict(kind='cap', slope=26), wall=dict(kind='ledge', bw=300, bh=52, mortar='#5d5040', cols=['#a8916b', '#8f7b5c', '#b89f74', '#7d6f5a', '#c3ad84', '#94887a', '#6f604c'], jit=.16))),
    'f-scroll': dict(tip='lily', collar=('vase', 'ball'), lobes=1, leafW=1.7, leafL=1.05, tipw=14, ends={'Волута': None}, hammer=dict(frame=26),
        masonry=dict(pillar=dict(kind='quoins', bw=112, bh=76, mortar='#cdc2ac', cols=['#b3a27c', '#7f817c', '#beb18e', '#9b937d', '#6e726f']), wall=dict(kind='flags', size=235, mortar='#827a62', cols=['#b3a27c', '#a89467', '#beb18e', '#9c885c', '#777a75', '#b8ad90', '#8f8b7c']), coping='roll', cap='brickcap')),
    'f-spears': dict(tip='spear', tipR=12, collar='bells', masonry=dict(pillar=dict(kind='blocks', bw=600, bh=300, joint=5, bevel=3, mortar='#cfc6b2', jit=.03), wall=dict(kind='blocks', bw=520, bh=375, joint=5, bevel=3, mortar='#cfc6b2', jit=.03))),
    'f-rings': dict(patchy=.03),
    'f-wall-arch': dict(tip='veined', tipR=12, collar='bells', clamp=1, hammer=dict(frame=22), masonry=dict(pillar=dict(kind='framed', frame='#ebe0c8', fw=62), wall=dict(kind='framed', frame='#ebe0c8', fw=80, bay=1150))),
    'f-sag': dict(tip='lily', tipw=14, leafTurn=0, hammer={'frame': 20, 'Стойка': 0, 'Долна рамка': 0}, masonry=dict(wall=dict(kind='ledge', bw=170, bh=225, mortar='#b9ac8c', cols=['#d9cfb2', '#d2c7a6', '#e2d9bf', '#cbbf9c', '#ddd2b2'], jit=.05))),
    'f-vine': dict(leafFine=.42, leafTurn=0, leafW=1.22, leafL=1.06, lobes=0, patchy=.05, masonry=dict(cap=dict(kind='cap', slope=22), wall=dict(kind='bricks', bw=230, bh=66, joint=9, mortar='#a08878', cols=['#8a4a3c', '#7a4034', '#954f3e', '#6f3b31']))),
    'f-tower': dict(tip='leaf', tipR=13, leafTurn=0, patchy=.02, masonry=dict(cap=dict(kind='steps', steps=[(0, .34, 26), (.34, .62, 12), (.62, 1, 0)]))),
    'f-ovals': dict(tip='balltop', tipR=17, collar='neck', beads=['Горна рамка', 'Втора рамка', 'Долна рамка'], ends={'C-волута': 'knob', 'Стрък': 'knob'},
        masonry=dict(cap=dict(kind='flared', lean=52), pillar=dict(kind='blocks', bw=900, bh=270, joint=34, bevel=12, proud=22, mortar='#3b302c', cols=['#5b4a44', '#54443e', '#62504a'], jit=.04))),
    # ---- gates
    'g-arch-spears': dict(tip='pyramid', tipR=13, lock=True, masonry=dict(pillar=dict(kind='ledge', bw=290, bh=50, mortar='#5f5c54', cols=['#8d8779', '#7c776c', '#9a917d', '#757570', '#a3957b', '#85796a'], jit=.10), wall=dict(kind='ledge', bw=290, bh=50, mortar='#5f5c54', cols=['#8d8779', '#7c776c', '#9a917d', '#757570', '#a3957b', '#85796a'], jit=.10))),
    'g-arch-scroll': dict(tip='pyramid', tipR=33, ends={'*': 'snub'}, nolock=True, patchy=.03),
    'g-panel-arch': dict(tip='leaf', tipR=15, ropes=['Междинна рамка'], corner=1.35, castW=.85, castH=.85, nolock=True, masonry=dict(pillar=dict(kind='blocks', bw=340, bh=205, joint=9, mortar='#8f8f89', jit=.05), cap=dict(kind='cap', slope=40))),
    'g-wicket': dict(tip='veined', tipR=13, collar='vase', lock=True, hammer=dict(frame=13), masonry=dict(pillar=dict(kind='blocks', bw=600, bh=320, joint=5, bevel=3, mortar='#cfc6b2', jit=.03))),
    'g-garage': dict(lock=True, bronze=False, ends={'*': 'snub'}, corner=1.4),
    'g-panel-scroll': dict(lock=True, fieldRope=True, roseR=62, petals=8, corner=1.1, cornerIn=30),
    'g-yard': dict(),
    'g-wicket-arch': dict(collar='bells', lock=True, lobes=1, leafW=1.5, ends={'*': 'knob'}, masonry=dict(plinth=dict(kind='bricks', bw=210, bh=72, joint=9, mortar='#c9bca9', cols=['#7a4335', '#6a3c30', '#855040', '#5f4036']))),
    # ---- railings
    'r-classic': dict(shoe=True, hammer=dict(wave=16), patchy=.03),
    'r-rings': dict(shoe=True, collar='ball', ends={'*': 'snub'}),
    'r-scroll': dict(collar='spindle', collarSquare=.6, ends={'*': 'knob'}, masonry=dict(slab=dict(kind='moulded', prof=[(20, 0), (62, 0), (62, 30), (52, 38), (52, 62), (40, 72), (30, 92), (30, 112), (14, 124), (8, 150), (0, 160)]))),
    'r-lattice': dict(petals=14, ends={'*': 'knob'}, masonry=dict(slab='flashed')),
    'r-grid': dict(petals=6, masonry=dict(slab=dict(kind='flashed', edge='#eceadf'))),
    'r-side': dict(),
    'r-spirals': dict(shoe=True, patchy=.02),
    'r-balusters': dict(shoe=True, collar='baluster', ends={'*': 'knob'}, masonry=dict(pillar=dict(kind='column'), slab=dict(kind='flashed', edge='#33383a'))),
    'r-wave': dict(ends={'*': 'snub'}, masonry=dict(pillar=dict(kind='footed', base='#b8a468', steps=[(0, 70, 46), (70, 96, 34), (96, 122, 40), (122, 150, 24), (150, 172, 12)]))),
    'r-knot': dict(shoe=True, ends={'*': 'knob'}),
    # ---- beds
    'b-canopy': dict(channels=[1900, 1500, 1100, 700]), 'b-spiral': dict(ends={'*': None}), 'b-swags': dict(), 'b-classic': dict(), 'b-heart': dict(), 'b-fan': dict(), 'b-scroll': dict(ends={'*': None}),
    'b-ribbon': dict(), 'b-drop': dict(ends={'*': None}), 'b-hearts': dict(leafTurn=0, ends={'*': None}), 'b-crown': dict(leafTurn=0, petals=12, ends={'*': 'flare', 'Горна рамка (корона)': 'taper', 'Лилия': None}),
}
