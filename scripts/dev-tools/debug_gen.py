from app.services.relationship_engine import RelationshipEngine
from app.models.family_tree import Gender, ParentRelationshipType
import uuid

g = RelationshipEngine()
M = lambda s: uuid.UUID('00000001-0000-0000-0000-' + '0'*(12-len(s)) + s)

g.add_person(M('000'), 'Root', 'Test', Gender.MALE, birth_year=1900)
g.add_person(M('010'), 'Child', 'Test', Gender.MALE, birth_year=1925)
g.add_person(M('020'), 'Grandchild', 'Test', Gender.MALE, birth_year=1950)

g.add_parent_child(M('000'), M('010'), ParentRelationshipType.BIOLOGICAL)
g.add_parent_child(M('010'), M('020'), ParentRelationshipType.BIOLOGICAL)

g.build()

print('Generations:')
print(f'  Root (M000): {g.get_generation(M("000"))}')
print(f'  Child (M010): {g.get_generation(M("010"))}')
print(f'  Grandchild (M020): {g.get_generation(M("020"))}')

print()
print(f'children dict: { {str(k): [(str(c), str(t)) for c, t in v] for k, v in g.children.items()} }')
