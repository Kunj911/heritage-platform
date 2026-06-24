import sys
sys.path.insert(0, '.')
from app.services.relationship_engine import RelationshipEngine, compute_generations
from app.models.family_tree import Gender, ParentRelationshipType
from uuid import UUID

M = lambda s: UUID('00000001-0000-0000-0000-' + '0'*(12-len(s)) + s)
g = RelationshipEngine()

def P(pid, fn, gender, **kw):
    g.add_person(pid, fn, 'Patel', gender, **kw)

P(M('000'), 'Chimanlal', Gender.MALE, birth_year=1900)
P(M('001'), 'Jamanben', Gender.FEMALE, birth_year=1902)
P(M('010'), 'Mohanlal', Gender.MALE, birth_year=1925)
P(M('011'), 'Shantaben', Gender.FEMALE, birth_year=1928)
P(M('020'), 'Ramesh', Gender.MALE, birth_year=1950)
P(M('021'), 'Sushila', Gender.FEMALE, birth_year=1953)
P(M('030'), 'Amit', Gender.MALE, birth_year=1978)
P(M('031'), 'Priya', Gender.FEMALE, birth_year=1980)

g.add_parent_child(M('000'), M('010'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('001'), M('010'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('010'), M('020'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('011'), M('020'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('020'), M('030'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('021'), M('030'), ParentRelationshipType.BIOLOGICAL)
g.add_marriage(M('010'), M('011'))
g.add_marriage(M('020'), M('021'))
g.add_marriage(M('030'), M('031'))

g.build()

print(f'children dict keys: {sorted([str(k)[-3:] for k in g.children.keys()])}')
children_flat = {str(c)[-3:] for cids in g.children.values() for c,_ in cids}
print(f'children flat: {sorted(children_flat)}')

# Manual generation computation debug
from app.services.relationship_engine import compute_generations
gens = compute_generations(g.persons, g.children)
print(f'\nRaw generations:')
for k in sorted(gens.keys(), key=lambda x: str(x)):
    print(f'  {str(k)[-3:]}: gen={gens[k]}')

print(f'\nAfter spouse alignment (build):')
for pid in sorted(g.persons.keys(), key=lambda x: str(x)):
    print(f'  {str(pid)[-3:]}: gen={g.get_generation(pid)}')
