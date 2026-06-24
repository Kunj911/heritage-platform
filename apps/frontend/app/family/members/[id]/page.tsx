"use client";

import { useEffect, useState, useMemo } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "../../../../stores/auth";
import { useFamilyTreeStore } from "../../../../stores/family-tree";
import { familyTreeService } from "../../../../services/family-tree";
import { familyService } from "../../../../services/family";
import { getFullName, getInitials, getLifespan } from "../../tree/utils/helpers";
import { getRelationshipColor, COLORS } from "../../tree/utils/constants";
import { PersonForm } from "../../../../components/members/PersonForm";
import { AddRelationshipModal } from "../../../../components/members/AddRelationshipModal";
import { AddMarriageModal } from "../../../../components/members/AddMarriageModal";
import { ConfirmDeleteDialog } from "../../../../components/members/ConfirmDeleteDialog";
import { Button } from "../../../../components/ui/Button";
import type { Family } from "../../../../types";
import type { PersonDTO } from "../../../../services/family-tree";

export default function PersonDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const { persons, relationships, marriages, fetchTree, relationshipLabelMap, viewerId, isLoading, fetchRelationshipsAsViewer } = useFamilyTreeStore();
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [loadingFamily, setLoadingFamily] = useState(true);

  const [showEditModal, setShowEditModal] = useState(false);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [showAddRelationship, setShowAddRelationship] = useState(false);
  const [showAddMarriage, setShowAddMarriage] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    setLoadingFamily(true);
    familyService.getFamilies()
      .then((fams) => {
        setFamilies(fams);
        if (fams.length > 0) {
          setActiveFamilyId(fams[0].id);
        }
      })
      .catch(() => {})
      .finally(() => setLoadingFamily(false));
  }, [isAuthenticated]);

  useEffect(() => {
    if (activeFamilyId) {
      fetchTree(activeFamilyId).catch(() => {});
    }
  }, [activeFamilyId, fetchTree]);

  const person = persons.find((p) => p.id === params.id);

  const relLabel = person
    ? person.id === viewerId ? "You" : (relationshipLabelMap[person.id] || "")
    : "";

  const isViewer = person?.id === viewerId;

  const spouses = useMemo(() => {
    if (!person) return [];
    return marriages
      .filter((m) => m.spouse_1_id === person.id || m.spouse_2_id === person.id)
      .map((m) => {
        const spouseId = m.spouse_1_id === person.id ? m.spouse_2_id : m.spouse_1_id;
        const spouse = persons.find((p) => p.id === spouseId);
        return { marriage: m, spouse };
      });
  }, [person, marriages, persons]);

  const parents = useMemo(() => {
    if (!person) return [];
    return relationships
      .filter((r) => r.child_id === person.id)
      .map((r) => persons.find((p) => p.id === r.parent_id))
      .filter((p): p is PersonDTO => p !== undefined);
  }, [person, relationships, persons]);

  const children = useMemo(() => {
    if (!person) return [];
    return relationships
      .filter((r) => r.parent_id === person.id)
      .map((r) => persons.find((p) => p.id === r.child_id))
      .filter((p): p is PersonDTO => p !== undefined);
  }, [person, relationships, persons]);

  const siblings = useMemo(() => {
    if (!person) return [];
    const parentIds = relationships
      .filter((r) => r.child_id === person.id)
      .map((r) => r.parent_id);
    return relationships
      .filter((r) => parentIds.includes(r.parent_id) && r.child_id !== person.id)
      .map((r) => persons.find((p) => p.id === r.child_id))
      .filter((p): p is PersonDTO => p !== undefined)
      .filter((p, i, arr) => arr.findIndex((x) => x.id === p.id) === i);
  }, [person, relationships, persons]);

  const handleEdit = async (data: any) => {
    setActionError(null);
    try {
      await familyTreeService.updatePerson(params.id, {
        first_name: data.first_name,
        middle_name: data.middle_name || null,
        last_name: data.last_name || null,
        nickname: data.nickname || null,
        gender: data.gender,
        date_of_birth: data.date_of_birth || null,
        date_of_death: data.date_of_death || null,
        living_status: data.living_status,
        birth_year: data.birth_year ? parseInt(data.birth_year) : null,
        death_year: data.death_year ? parseInt(data.death_year) : null,
        birth_place: data.birth_place || null,
        death_place: data.death_place || null,
        native_village: data.native_village || null,
        photo_url: data.photo_url || null,
        biography: data.biography || null,
      });
      if (activeFamilyId) await fetchTree(activeFamilyId);
      setShowEditModal(false);
    } catch (err: any) {
      setActionError(err.message || "Failed to update person");
    }
  };

  const handleDelete = async () => {
    setActionError(null);
    try {
      await familyTreeService.deletePerson(params.id);
      router.push("/family/members");
    } catch (err: any) {
      setActionError(err.message || "Failed to delete person");
    }
  };

  const handleAddRelationship = async (parent_id: string, child_id: string, relationship_type: string) => {
    setActionError(null);
    try {
      await familyTreeService.createRelationship({ parent_id, child_id, relationship_type });
      if (activeFamilyId) await fetchTree(activeFamilyId);
    } catch (err: any) {
      setActionError(err.message || "Failed to add relationship");
    }
  };

  const handleAddMarriage = async (spouse_1_id: string, spouse_2_id: string, marriage_date: string, status: string) => {
    setActionError(null);
    try {
      await familyTreeService.createMarriage({
        spouse_1_id,
        spouse_2_id,
        marriage_date: marriage_date || undefined,
        status,
      });
      if (activeFamilyId) await fetchTree(activeFamilyId);
    } catch (err: any) {
      setActionError(err.message || "Failed to add marriage");
    }
  };

  if (authLoading || loadingFamily) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-32 bg-charcoal/10 dark:bg-cream/10 rounded" />
            <div className="h-40 w-full bg-charcoal/10 dark:bg-cream/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  if (!person) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <Link href="/family/members" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Members</Link>
          <h1 className="text-3xl font-bold font-display text-text">Person Not Found</h1>
          <p className="text-text-secondary mt-2">This person does not exist or has been removed.</p>
        </div>
      </div>
    );
  }

  const gColor = person.gender === "male" ? COLORS.MALE : person.gender === "female" ? COLORS.FEMALE : COLORS.ACCENT;

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link href="/family/members" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Members</Link>

        {/* Header Card */}
        <div className="rounded-xl bg-bg-card border border-border p-6 mb-6">
          <div className="flex items-start gap-4">
            <div
              className="w-16 h-16 rounded-full flex items-center justify-center text-xl font-bold text-white shrink-0 overflow-hidden"
              style={{ backgroundColor: gColor }}
            >
              {person.photo_url ? (
                <img src={person.photo_url} alt="" className="w-full h-full object-cover" />
              ) : getInitials(person)}
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between gap-2">
                <h1 className="text-2xl font-bold font-display text-text truncate">{getFullName(person)}</h1>
                {isViewer && (
                  <span className="text-xs px-2 py-0.5 rounded-full bg-amber-500/20 text-amber-500 font-semibold shrink-0">
                    You
                  </span>
                )}
              </div>
              {person.nickname && (
                <p className="text-sm italic text-text-muted">&ldquo;{person.nickname}&rdquo;</p>
              )}
              <p className="text-sm text-text-secondary mt-0.5">{getLifespan(person)}</p>

              <div className="flex flex-wrap gap-2 mt-3">
                {relLabel && (
                  <span className="text-xs px-2 py-0.5 rounded-full font-medium"
                    style={{ backgroundColor: `${getRelationshipColor(relLabel)}22`, color: getRelationshipColor(relLabel) }}>
                    {relLabel}
                  </span>
                )}
                {person.generation_level !== null && (
                  <span className="text-xs px-2 py-0.5 rounded-full bg-primary/10 text-primary">
                    Gen {person.generation_level}
                  </span>
                )}
                <span className="text-xs px-2 py-0.5 rounded-full bg-bg-card text-text-secondary border border-border capitalize">
                  {person.gender}
                </span>
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  person.living_status
                    ? "bg-green-500/10 text-green-500"
                    : "bg-slate-500/10 text-slate-500"
                }`}>
                  {person.living_status ? "Living" : "Deceased"}
                </span>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-wrap gap-2 mt-4 pt-4 border-t border-border">
            <Button variant="outline" size="sm" onClick={() => setShowEditModal(true)}>Edit</Button>
            <Button variant="outline" size="sm" onClick={() => setShowAddRelationship(true)}>Add Parent/Child</Button>
            <Button variant="outline" size="sm" onClick={() => setShowAddMarriage(true)}>Add Marriage</Button>
            <Button variant="danger" size="sm" onClick={() => setShowDeleteDialog(true)}>Delete</Button>
          </div>

          {actionError && (
            <p className="text-xs text-red-500 mt-2">{actionError}</p>
          )}
        </div>

        {/* Biography */}
        {person.biography && (
          <div className="rounded-xl bg-bg-card border border-border p-6 mb-6">
            <h2 className="text-sm font-semibold text-text mb-2">Biography</h2>
            <p className="text-sm text-text-secondary leading-relaxed">{person.biography}</p>
          </div>
        )}

        {/* Details Grid */}
        <div className="rounded-xl bg-bg-card border border-border p-6 mb-6">
          <h2 className="text-sm font-semibold text-text mb-3">Details</h2>
          <div className="grid grid-cols-2 gap-3 text-sm">
            {person.birth_place && (
              <>
                <span className="text-text-muted">Birth Place</span>
                <span className="text-text text-right">{person.birth_place}</span>
              </>
            )}
            {person.native_village && (
              <>
                <span className="text-text-muted">Native Village</span>
                <span className="text-text text-right">{person.native_village}</span>
              </>
            )}
            {person.date_of_birth && (
              <>
                <span className="text-text-muted">Date of Birth</span>
                <span className="text-text text-right">{new Date(person.date_of_birth).toLocaleDateString()}</span>
              </>
            )}
            {person.death_place && (
              <>
                <span className="text-text-muted">Death Place</span>
                <span className="text-text text-right">{person.death_place}</span>
              </>
            )}
            {person.date_of_death && (
              <>
                <span className="text-text-muted">Date of Death</span>
                <span className="text-text text-right">{new Date(person.date_of_death).toLocaleDateString()}</span>
              </>
            )}
            {person.branch_name && (
              <>
                <span className="text-text-muted">Branch</span>
                <span className="text-text text-right">{person.branch_name}</span>
              </>
            )}
          </div>
        </div>

        {/* Spouses */}
        {spouses.length > 0 && (
          <div className="rounded-xl bg-bg-card border border-border p-6 mb-6">
            <h2 className="text-sm font-semibold text-text mb-3">
              {spouses.length > 1 ? "Spouses" : "Spouse"}
            </h2>
            <div className="space-y-2">
              {spouses.map(({ marriage, spouse }) => {
                if (!spouse) return null;
                return (
                <Link
                  key={spouse.id}
                  href={`/family/members/${spouse.id}`}
                  className="flex items-center gap-3 p-2 rounded-lg hover:bg-border/50 transition-colors"
                >
                  <div
                    className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white shrink-0"
                    style={{ backgroundColor: spouse.gender === "male" ? COLORS.MALE : COLORS.FEMALE }}
                  >
                    {spouse.photo_url ? (
                      <img src={spouse.photo_url} alt="" className="w-full h-full object-cover rounded-full" />
                    ) : getInitials(spouse)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <span className="text-sm font-medium text-text">{getFullName(spouse)}</span>
                    {marriage.marriage_date && (
                      <span className="text-xs text-text-muted ml-2">
                        {new Date(marriage.marriage_date).toLocaleDateString()}
                      </span>
                    )}
                    {marriage.status !== "active" && (
                      <span className="text-xs text-text-muted ml-2 capitalize">({marriage.status})</span>
                    )}
                  </div>
                  <span className="text-text-muted">&rarr;</span>
                </Link>
                );
              })}
            </div>
          </div>
        )}

        {/* Parents */}
        {parents.length > 0 && (
          <div className="rounded-xl bg-bg-card border border-border p-6 mb-6">
            <h2 className="text-sm font-semibold text-text mb-3">Parents</h2>
            <div className="space-y-2">
              {parents.map((p) => (
                <Link
                  key={p.id}
                  href={`/family/members/${p.id}`}
                  className="flex items-center gap-3 p-2 rounded-lg hover:bg-border/50 transition-colors"
                >
                  <div
                    className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white shrink-0"
                    style={{ backgroundColor: p.gender === "male" ? COLORS.MALE : COLORS.FEMALE }}
                  >
                    {p.photo_url ? (
                      <img src={p.photo_url} alt="" className="w-full h-full object-cover rounded-full" />
                    ) : getInitials(p)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <span className="text-sm font-medium text-text">{getFullName(p)}</span>
                    <span className="text-xs text-text-muted ml-2">{relationshipLabelMap[p.id] || ""}</span>
                  </div>
                  <span className="text-text-muted">&rarr;</span>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Children */}
        {children.length > 0 && (
          <div className="rounded-xl bg-bg-card border border-border p-6 mb-6">
            <h2 className="text-sm font-semibold text-text mb-3">Children</h2>
            <div className="space-y-2">
              {children.map((c) => (
                <Link
                  key={c.id}
                  href={`/family/members/${c.id}`}
                  className="flex items-center gap-3 p-2 rounded-lg hover:bg-border/50 transition-colors"
                >
                  <div
                    className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white shrink-0"
                    style={{ backgroundColor: c.gender === "male" ? COLORS.MALE : COLORS.FEMALE }}
                  >
                    {c.photo_url ? (
                      <img src={c.photo_url} alt="" className="w-full h-full object-cover rounded-full" />
                    ) : getInitials(c)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <span className="text-sm font-medium text-text">{getFullName(c)}</span>
                    <span className="text-xs text-text-muted ml-2">{relationshipLabelMap[c.id] || ""}</span>
                  </div>
                  <span className="text-text-muted">&rarr;</span>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Siblings */}
        {siblings.length > 0 && (
          <div className="rounded-xl bg-bg-card border border-border p-6 mb-6">
            <h2 className="text-sm font-semibold text-text mb-3">Siblings</h2>
            <div className="space-y-2">
              {siblings.map((s) => (
                <Link
                  key={s.id}
                  href={`/family/members/${s.id}`}
                  className="flex items-center gap-3 p-2 rounded-lg hover:bg-border/50 transition-colors"
                >
                  <div
                    className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white shrink-0"
                    style={{ backgroundColor: s.gender === "male" ? COLORS.MALE : COLORS.FEMALE }}
                  >
                    {s.photo_url ? (
                      <img src={s.photo_url} alt="" className="w-full h-full object-cover rounded-full" />
                    ) : getInitials(s)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <span className="text-sm font-medium text-text">{getFullName(s)}</span>
                    <span className="text-xs text-text-muted ml-2">{relationshipLabelMap[s.id] || ""}</span>
                  </div>
                  <span className="text-text-muted">&rarr;</span>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Empty State */}
        {parents.length === 0 && children.length === 0 && spouses.length === 0 && siblings.length === 0 && (
          <div className="rounded-xl bg-bg-card border border-border p-6 mb-6 text-center">
            <p className="text-sm text-text-muted">No known relations yet.</p>
            <p className="text-xs text-text-muted mt-1">Use the buttons above to add parents, children, or spouses.</p>
          </div>
        )}
      </div>

      {/* Modals */}
      <PersonForm
        isOpen={showEditModal}
        onClose={() => setShowEditModal(false)}
        onSubmit={handleEdit}
        initialData={person}
        title="Edit Person"
      />

      <AddRelationshipModal
        isOpen={showAddRelationship}
        onClose={() => setShowAddRelationship(false)}
        persons={persons}
        preselectedPersonId={person.id}
        onSubmit={handleAddRelationship}
      />

      <AddMarriageModal
        isOpen={showAddMarriage}
        onClose={() => setShowAddMarriage(false)}
        persons={persons}
        preselectedPersonId={person.id}
        onSubmit={handleAddMarriage}
      />

      <ConfirmDeleteDialog
        isOpen={showDeleteDialog}
        onClose={() => setShowDeleteDialog(false)}
        onConfirm={handleDelete}
        personName={getFullName(person)}
      />
    </div>
  );
}
