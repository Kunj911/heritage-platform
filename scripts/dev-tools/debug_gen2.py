import sys
sys.path.insert(0, '.')
from app.services.relationship_engine import RelationshipEngine
from app.models.family_tree import Gender, ParentRelationshipType
from uuid import UUID

M = lambda s: UUID('00000001-0000-0000-0000-' + '0'*(12-len(s)) + s)
g = RelationshipEngine()

def P(pid, fn, gender, **kw):
    g.add_person(pid, fn, 'Patel', gender, **kw)

P(M('000'), 'Chimanlal', Gender.MALE, birth_year=1900)
P(M('001'), 'Jamanben', Gender.FEMALE, birth_year=1902)
P(M('010'), 'Mohanlal', Gender.MALE, birth_year=1925)
P(M('020'), 'Ramesh', Gender.MALE, birth_year=1950)
P(M('030'), 'Amit', Gender.MALE, birth_year=1978)

g.add_parent_child(M('000'), M('010'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('001'), M('010'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('010'), M('020'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('020'), M('030'), ParentRelationshipType.BIOLOGICAL)

g.build()

print('Generations:')
for pid in [M('000'), M('001'), M('010'), M('020'), M('030')]:
    print(f'  {pid}: gen={g.get_generation(pid)}')

print()
print(f'gap M010->M030: {g._generation_gap(M("010"), M("030"))}')
print(f'gap M020->M030: {g._generation_gap(M("020"), M("030"))}')
print(f'gap M000->M030: {g._generation_gap(M("000"), M("030"))}')

r = g.infer(M('030'), M('020'))
print(f'Amit->Ramesh: {r.label}')
