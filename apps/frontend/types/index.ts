// apps/frontend/types/index.ts

export interface Permission {
  id: string;
  name: string;
  description?: string;
}

export interface Role {
  id: string;
  name: string;
  description?: string;
  permissions?: Permission[];
}

export interface User {
  id: string;
  email: string;
  first_name?: string;
  last_name?: string;
  display_name?: string;
  status?: string;
  is_active: boolean;
  roles?: Role[];
  permissions?: string[];
  onboarding_completed?: boolean;
  active_family_id?: string | null;
  linked_person_id?: string | null;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Location {
  id: string;
  latitude: number;
  longitude: number;
  address?: string;
  country?: string;
  region?: string;
}

export interface HistoricalPeriod {
  id: string;
  name: string;
  start_year?: number;
  end_year?: number;
  description?: string;
}

export interface HeritageCategory {
  id: string;
  name: string;
  slug: string;
  description?: string;
}

export interface HeritageTag {
  id: string;
  name: string;
  slug: string;
}

export interface HeritageAsset {
  id: string;
  asset_code: string;
  title: string;
  slug: string;
  summary?: string;
  description?: string;
  heritage_type: "tangible" | "intangible";
  preservation_status: "intact" | "endangered" | "ruins" | "lost";
  visibility_level: "public" | "restricted" | "private";
  verification_status: "unverified" | "moderated" | "verified";
  location_id?: string;
  location?: Location;
  historical_period_id?: string;
  historical_period?: HistoricalPeriod;
  category_id?: string;
  category?: HeritageCategory;
  tags?: HeritageTag[];
  created_at: string;
  updated_at: string;
}

export interface SearchFilter {
  query?: string;
  heritage_type?: string;
  preservation_status?: string;
  category_id?: string;
  historical_period_id?: string;
  country?: string;
  region?: string;
  north?: number;
  south?: number;
  east?: number;
  west?: number;
  latitude?: number;
  longitude?: number;
  radius_meters?: number;
}

export interface SearchResult {
  asset: HeritageAsset;
  distance_meters?: number;
  score?: number;
}

export interface AutocompleteResponse {
  query: string;
  suggestions: string[];
}

export interface MediaMetadata {
  id: string;
  file_size?: number;
  mime_type?: string;
  resolution?: string;
  duration_seconds?: number;
  capture_date?: string;
  camera_make?: string;
  camera_model?: string;
  gps_latitude?: number;
  gps_longitude?: number;
}

export interface MediaAsset {
  id: string;
  title: string;
  description?: string;
  file_url: string;
  media_type: "image" | "video" | "audio" | "document" | "3d";
  mime_type: string;
  license_type?: string;
  copyright_owner?: string;
  status: "pending" | "processing" | "ready" | "failed";
  metadata?: MediaMetadata;
  created_at: string;
}

export interface ProtectedZone {
  id: string;
  name: string;
  zone_type: string;
  wkt_geometry: string;
  description?: string;
  status: string;
}

export interface Geofence {
  id: string;
  name: string;
  heritage_asset_id: string;
  latitude: number;
  longitude: number;
  radius_meters: number;
  trigger_type: "enter" | "exit" | "dwell";
}

export interface MapLayer {
  id: string;
  name: string;
  layer_type: "assets" | "zones" | "boundaries" | "heat" | "custom";
  is_visible: boolean;
  style_json?: Record<string, any>;
}

export interface Family {
  id: string;
  name: string;
  origin_culture?: string;
  primary_language?: string;
  cuisine_type?: string;
  family_crest_url?: string;
  description?: string;
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyMember {
  id: string;
  family_id: string;
  user_id?: string;
  first_name: string;
  last_name?: string;
  relationship_type: string;
  birth_year?: number;
  death_year?: number;
  biography?: string;
  photo_url?: string;
  generation?: number;
  parent_id?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyTradition {
  id: string;
  family_id: string;
  name: string;
  title?: string;
  category: string;
  description?: string;
  frequency?: string;
  origin_story?: string;
  media_urls?: Record<string, any>;
  associated_members?: any[];
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyStory {
  id: string;
  family_id: string;
  title: string;
  narrative?: string;
  storyteller_id?: string;
  story_type?: string;
  era?: string;
  location_id?: string;
  cover_image?: string;
  media_urls?: Record<string, any>;
  media_attachments?: any[];
  visibility?: string;
  is_featured?: boolean;
  author_member_id?: string;
  created_by?: string;
  created_by_relationship?: string | null;
  created_at: string;
  updated_at: string;
}

export interface FamilyFestival {
  id: string;
  family_id: string;
  festival_name: string;
  description?: string;
  family_significance?: string;
  preparation_steps?: any[];
  rituals?: any[];
  associated_recipes?: any[];
  associated_stories?: any[];
  photos?: any[];
  videos?: any[];
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyHeirloom {
  id: string;
  family_id: string;
  name: string;
  description?: string;
  current_owner?: string;
  historical_owner?: string;
  origin_date?: string;
  media?: any[];
  location?: string;
  story?: string;
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyBusiness {
  id: string;
  family_id: string;
  business_name: string;
  founder?: string;
  founded_date?: string;
  industry?: string;
  history?: string;
  timeline?: any[];
  photos?: any[];
  documents?: any[];
  achievements?: any[];
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyEvent {
  id: string;
  family_id: string;
  title: string;
  event_type: string;
  description?: string;
  event_date?: string;
  event_year?: number;
  associated_members?: any[];
  photos?: any[];
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface ArchiveDocument {
  id: string;
  family_id: string;
  title: string;
  description?: string;
  document_type: string;
  file_url?: string;
  uploaded_by?: string;
  associated_members?: any[];
  visibility: string;
  preservation_metadata?: any;
  tags?: any[];
  linked_stories?: any[];
  linked_events?: any[];
  linked_recipes?: any[];
  created_at: string;
  updated_at: string;
}

export interface AlbumItem {
  id: string;
  album_id: string;
  item_type: string;
  item_id?: string;
  file_url?: string;
  caption?: string;
  sort_order: number;
  created_at: string;
}

export interface FamilyAlbum {
  id: string;
  family_id: string;
  name: string;
  description?: string;
  album_type?: string;
  cover_photo_url?: string;
  created_by?: string;
  year?: number;
  items?: AlbumItem[];
  created_at: string;
  updated_at: string;
}

export interface TimelineEvent {
  id: string;
  family_id: string;
  title: string;
  description?: string;
  event_type: string;
  event_date?: string;
  event_year?: number;
  is_highlighted: boolean;
  latitude?: number;
  longitude?: number;
  location_metadata?: any;
  linked_members?: any[];
  linked_stories?: any[];
  linked_recipes?: any[];
  linked_documents?: any[];
  linked_traditions?: any[];
  linked_businesses?: any[];
  linked_heirlooms?: any[];
  linked_events?: any[];
  linked_media?: any[];
  created_by?: string;
  created_by_relationship?: string | null;
  created_at: string;
  updated_at: string;
}

export interface FamilyMilestone {
  id: string;
  family_id: string;
  title: string;
  description?: string;
  milestone_type: string;
  year?: number;
  is_highlighted: boolean;
  linked_event_id?: string;
  linked_members?: any[];
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface TimelineEntry {
  id: string;
  title: string;
  description?: string;
  event_type: string;
  event_date?: string;
  event_year?: number;
  is_highlighted: boolean;
  source: string;
  source_id?: string;
  linked_members?: any[];
  linked_stories?: any[];
  linked_recipes?: any[];
  linked_documents?: any[];
  linked_traditions?: any[];
  linked_businesses?: any[];
  linked_heirlooms?: any[];
  linked_media?: any[];
  created_by?: string;
  created_by_relationship?: string | null;
  created_at: string;
}

export interface MasterTimeline {
  entries: TimelineEntry[];
  total: number;
  decades: string[];
  event_types: string[];
}

export interface LifeJourney {
  member_name: string;
  member_id: string;
  entries: TimelineEntry[];
}

export interface BranchTimeline {
  branch_name: string;
  branch_id?: string;
  entries: TimelineEntry[];
}

export interface FamilyGrowth {
  growth: { year: number; member_count: number }[];
}

export interface TimelineWidget {
  recent_additions: TimelineEntry[];
  upcoming_anniversaries: TimelineEntry[];
  this_day: TimelineEntry[];
  recent_contributions: TimelineEntry[];
}

export interface FamilyMigration {
  id: string;
  family_id: string;
  from_location: string;
  to_location: string;
  year?: number;
  reason?: string;
  story?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyRecipe {
  id: string;
  family_id: string;
  name: string;
  ingredients?: Record<string, any>;
  preparation?: string;
  occasion?: string;
  passed_down_by?: string;
  photo_url?: string;
  created_at: string;
  updated_at: string;
}

export interface FamilyOccupation {
  id: string;
  family_id: string;
  occupation_name: string;
  description?: string;
  generation_practiced?: string;
  created_at: string;
  updated_at: string;
}

export interface LocationCluster {
  id: string;
  zoom_level: number;
  cluster_id: string;
  latitude: number;
  longitude: number;
  asset_count: number;
  asset_ids: { ids: string[] };
}

// ---- Sprint 6 - Event Management ----

export interface FamilyEventExtended {
  id: string;
  family_id: string;
  title: string;
  event_type: string;
  description?: string;
  event_date?: string;
  event_year?: number;
  start_date?: string;
  end_date?: string;
  location?: string;
  organizer_id?: string;
  visibility: string;
  cover_image?: string;
  status: string;
  associated_members?: any[];
  associated_branches?: any[];
  is_reunion: boolean;
  is_highlighted: boolean;
  schedule?: any;
  budget_total?: number;
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface EventGuest {
  id: string;
  event_id: string;
  member_id: string;
  rsvp_status: string;
  invited_via?: string;
  invited_by?: string;
  notes?: string;
  responded_at?: string;
  created_at: string;
  member_name?: string;
  member_photo?: string;
  relationship?: string;
}

export interface EventDiscussion {
  id: string;
  event_id: string;
  author_id?: string;
  content: string;
  parent_id?: string;
  created_at: string;
  author_name?: string;
  replies?: EventDiscussion[];
}

export interface EventTask {
  id: string;
  event_id: string;
  title: string;
  description?: string;
  assignee_id?: string;
  status: string;
  due_date?: string;
  created_by?: string;
  created_at: string;
  updated_at: string;
  assignee_name?: string;
}

export interface EventBudgetItem {
  id: string;
  event_id: string;
  category: string;
  description?: string;
  amount: number;
  paid_by?: string;
  created_at: string;
}

export interface EventMedia {
  id: string;
  event_id: string;
  media_type: string;
  file_url: string;
  caption?: string;
  uploaded_by?: string;
  created_at: string;
}

export interface EventAnnouncement {
  id: string;
  event_id: string;
  title: string;
  content?: string;
  created_by?: string;
  created_at: string;
}

export interface BranchParticipation {
  id: string;
  event_id: string;
  branch_id: string;
  attendance_count: number;
  participation_pct?: number;
  contribution_pct?: number;
  created_at: string;
  branch_name?: string;
}

export interface EventArchive {
  id: string;
  event_id: string;
  archive_metadata?: any;
  is_permanent: boolean;
  archived_at: string;
}

export interface CalendarEntry {
  id: string;
  family_id: string;
  event_id?: string;
  entry_type: string;
  title: string;
  event_date?: string;
  event_year?: number;
  linked_member_id?: string;
  auto_generated: boolean;
  recurrence?: string;
  created_at: string;
  linked_member_name?: string;
}

export interface EventDetail {
  event: FamilyEventExtended;
  guests: EventGuest[];
  discussions: EventDiscussion[];
  tasks: EventTask[];
  budget_items: EventBudgetItem[];
  media_items: EventMedia[];
  announcements: EventAnnouncement[];
  branch_participations: BranchParticipation[];
  archives: EventArchive[];
}

export interface EventCenter {
  upcoming: FamilyEventExtended[];
  ongoing: FamilyEventExtended[];
  past: FamilyEventExtended[];
  reunions: FamilyEventExtended[];
  total: number;
}

export interface CalendarData {
  entries: CalendarEntry[];
  total: number;
  months: string[];
}

// ---- Sprint 7: Branch Intelligence System ----

export interface FamilyBranch {
  id: string;
  family_id: string;
  branch_name: string;
  description?: string;
  founder_id?: string;
  founding_date?: string;
  location?: string;
  parent_branch_id?: string;
  status: string;
  branch_story?: string;
  branch_photos?: any[];
  branch_documents?: any[];
  created_at: string;
  updated_at: string;
  founder_name?: string;
  parent_branch_name?: string;
  child_count: number;
  member_count: number;
  total_score?: number;
}

export interface BranchMember {
  id: string;
  branch_id: string;
  member_id: string;
  role?: string;
  joined_date?: string;
  created_at: string;
  member_name?: string;
  member_photo?: string;
}

export interface BranchMigration {
  id: string;
  branch_id: string;
  from_location: string;
  to_location: string;
  migration_year?: number;
  description?: string;
  migration_type: string;
  created_at: string;
}

export interface BranchAchievement {
  id: string;
  branch_id: string;
  title: string;
  description?: string;
  achievement_type: string;
  year?: number;
  created_at: string;
}

export interface BranchTimelineEvent {
  id: string;
  branch_id: string;
  title: string;
  description?: string;
  event_year?: number;
  event_type: string;
  created_at: string;
}

export interface BranchMedia {
  id: string;
  branch_id: string;
  media_type: string;
  file_url: string;
  caption?: string;
  uploaded_by?: string;
  created_at: string;
}

export interface BranchDocument {
  id: string;
  branch_id: string;
  title: string;
  description?: string;
  file_url?: string;
  document_type: string;
  uploaded_by?: string;
  created_at: string;
}

export interface BranchHeritageScore {
  id: string;
  branch_id: string;
  stories_score: number;
  recipes_score: number;
  events_score: number;
  archive_score: number;
  migration_score: number;
  heirlooms_score: number;
  photos_score: number;
  documents_score: number;
  total_score: number;
  calculated_at: string;
}

export interface BranchDashboard {
  branch: FamilyBranch;
  member_count: number;
  timeline_count: number;
  migration_count: number;
  achievement_count: number;
  media_count: number;
  document_count: number;
  total_score: number;
  recent_activity: BranchTimelineEvent[];
  upcoming_events: any[];
  migration_summary?: {
    origin?: string;
    current?: string;
    total_migrations: number;
  };
  timeline_highlights: BranchTimelineEvent[];
}

export interface BranchHierarchyNode {
  id: string;
  branch_name: string;
  description?: string;
  location?: string;
  status: string;
  member_count: number;
  child_branches: BranchHierarchyNode[];
}

export interface BranchInsights {
  largest_branch?: FamilyBranch;
  fastest_growing_branch?: FamilyBranch;
  oldest_branch?: FamilyBranch;
  most_active_branch?: FamilyBranch;
  most_preserved_branch?: FamilyBranch;
  most_documented_branch?: FamilyBranch;
  total_branches: number;
}

export interface BranchContributions {
  branch_id: string;
  branch_name: string;
  stories_count: number;
  recipes_count: number;
  events_count: number;
  archive_count: number;
  migration_count: number;
  heirlooms_count: number;
  photos_count: number;
  documents_count: number;
  total_contributions: number;
}

export interface ViewerBranchContext {
  your_branch?: FamilyBranch;
  related_branches: FamilyBranch[];
  nearby_branches: FamilyBranch[];
  ancestral_branch?: FamilyBranch;
  descendant_branches: FamilyBranch[];
}

export interface BranchSearchResult {
  results: FamilyBranch[];
  total: number;
  query: string;
}

// ---- Sprint 8: Heritage Analytics & Insights ----

export interface HeritageOverview {
  total_members: number;
  total_branches: number;
  total_stories: number;
  total_recipes: number;
  total_traditions: number;
  total_events: number;
  total_documents: number;
  total_photos: number;
  total_videos: number;
  total_migrations: number;
  total_heirlooms: number;
  total_occupations: number;
  total_businesses: number;
  total_festivals: number;
  total_albums: number;
  total_milestones: number;
  total_timeline_events: number;
}

export interface DecadeCount {
  decade: number;
  count: number;
}

export interface FamilyGrowth {
  members_per_decade: DecadeCount[];
  total_members: number;
  branches_per_year: DecadeCount[];
}

export interface MigrationRoute {
  from_location: string;
  to_location: string;
  count: number;
}

export interface MigrationAnalytics {
  total_migrations: number;
  origin_locations: string[];
  destination_locations: string[];
  most_common_routes: MigrationRoute[];
  migrations_per_decade: DecadeCount[];
}

export interface PreservationScore {
  total_score: number;
  stories_score: number;
  recipes_score: number;
  archives_score: number;
  traditions_score: number;
  events_score: number;
  migrations_score: number;
  max_possible: number;
  completeness_pct: number;
  breakdown: Record<string, any>;
}

export interface MissingHeritageItem {
  category: string;
  description: string;
  count: number;
  severity: string;
}

export interface MissingHeritage {
  members_without_photos: number;
  members_without_biographies: number;
  branches_without_stories: number;
  branches_without_migrations: number;
  events_without_archives: number;
  recipes_without_media: number;
  documents_missing_metadata: number;
  unverified_records: number;
  items: MissingHeritageItem[];
}

export interface ContributionSummary {
  total_stories: number;
  total_recipes: number;
  total_events: number;
  total_documents: number;
  total_photos: number;
  total_migrations: number;
  total_traditions: number;
  top_contributors: { name: string; stories: number }[];
}

export interface BranchAnalyticsItem {
  branch_id: string;
  branch_name: string;
  member_count: number;
  story_count: number;
  heritage_score: number;
  founding_date?: string;
}

export interface BranchAnalytics {
  largest_branch?: BranchAnalyticsItem;
  oldest_branch?: BranchAnalyticsItem;
  most_active_branch?: BranchAnalyticsItem;
  most_preserved_branch?: BranchAnalyticsItem;
  most_documented_branch?: BranchAnalyticsItem;
  total_branches: number;
  branches: BranchAnalyticsItem[];
}

export interface TimelineAnalytics {
  births_per_decade: DecadeCount[];
  events_per_decade: DecadeCount[];
  migrations_per_decade: DecadeCount[];
  total_births: number;
  total_events: number;
}

export interface ArchiveHealth {
  total_documents: number;
  documents_missing_metadata: number;
  unverified_records: number;
  tagged_records: number;
  documents_by_type: Record<string, number>;
  completeness_pct: number;
}

export interface EventAnalytics {
  total_events: number;
  events_by_type: Record<string, number>;
  reunion_count: number;
  events_per_year: DecadeCount[];
}

export interface TraditionAnalytics {
  total_traditions: number;
  traditions_with_media: number;
  traditions_without_media: number;
  traditions_by_category: Record<string, number>;
}

export interface GeographyDashboard {
  cities_represented: string[];
  states_represented: string[];
  countries_represented: string[];
  total_locations: number;
  migration_spread: Record<string, number>;
}

export interface MemberEngagement {
  total_members: number;
  members_with_stories: number;
  members_with_recipes: number;
  members_with_contributions: number;
}

export interface AnalyticsGoal {
  id: string;
  family_id: string;
  title: string;
  description?: string;
  goal_type: string;
  target_value: number;
  current_value: number;
  unit?: string;
  status: string;
  progress_pct: number;
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface Recommendation {
  id: string;
  family_id: string;
  branch_id?: string;
  title: string;
  description?: string;
  category: string;
  priority: string;
  status: string;
  created_at: string;
  resolved_at?: string;
  branch_name?: string;
}

export interface ViewerDashboard {
  your_branch_name?: string;
  your_stories: number;
  your_recipes: number;
  your_events: number;
  your_documents: number;
  your_contributions: number;
  your_heritage_impact: number;
}

export interface HeritageAnalytics {
  overview: HeritageOverview;
  growth: FamilyGrowth;
  migration: MigrationAnalytics;
  preservation: PreservationScore;
  missing_heritage: MissingHeritage;
  contributions: ContributionSummary;
  branch_analytics: BranchAnalytics;
  timeline: TimelineAnalytics;
  archive_health: ArchiveHealth;
  event_analytics: EventAnalytics;
  tradition_analytics: TraditionAnalytics;
  geography: GeographyDashboard;
  member_engagement: MemberEngagement;
  goals: AnalyticsGoal[];
  recommendations: Recommendation[];
}

// ---- Sprint 9: Family Governance & Heritage Preservation ----

export interface FamilyRole {
  id: string;
  family_id: string;
  family_member_id: string;
  role: string;
  branch_id?: string;
  assigned_by?: string;
  assigned_at: string;
  expires_at?: string;
  member_name?: string;
  branch_name?: string;
}

export interface VerificationRecord {
  id: string;
  family_id: string;
  content_type: string;
  content_id: string;
  status: string;
  verified_by?: string;
  verified_at?: string;
  supporting_evidence?: string;
  verification_notes?: string;
  submitted_by?: string;
  submitted_at?: string;
  created_at: string;
  verifier_name?: string;
  submitter_name?: string;
  content_title?: string;
}

export interface ReviewQueueItem {
  id: string;
  content_type: string;
  content_id: string;
  status: string;
  submitted_by?: string;
  submitter_name?: string;
  submitted_at?: string;
  content_title?: string;
}

export interface SourceAttribution {
  content_type: string;
  content_id: string;
  contributor_id?: string;
  contributor_name?: string;
  source?: string;
  created_at?: string;
  updated_at?: string;
  revision_count: number;
}

export interface RevisionHistory {
  id: string;
  content_type: string;
  content_id: string;
  original_version?: any;
  edited_version?: any;
  editor_id?: string;
  editor_name?: string;
  edit_reason?: string;
  created_at: string;
}

export interface HeritageCustodian {
  id: string;
  family_id: string;
  family_member_id: string;
  custodian_type: string;
  branch_id?: string;
  title?: string;
  assigned_at: string;
  notes?: string;
  is_active: boolean;
  member_name?: string;
  branch_name?: string;
}

export interface DuplicateFlag {
  id: string;
  family_id: string;
  content_type: string;
  primary_content_id: string;
  duplicate_content_id: string;
  primary_title?: string;
  duplicate_title?: string;
  similarity_score?: number;
  status: string;
  flagged_by?: string;
  resolved_by?: string;
  resolved_at?: string;
  created_at: string;
  flagger_name?: string;
}

export interface FamilyConstitution {
  id: string;
  family_id: string;
  family_values?: string;
  family_mission?: string;
  family_vision?: string;
  guiding_principles?: string;
  important_traditions?: string;
  community_expectations?: string;
  created_by?: string;
  updated_by?: string;
  created_at: string;
  updated_at: string;
}

export interface CouncilMember {
  id: string;
  family_id: string;
  family_member_id: string;
  council_role: string;
  title?: string;
  appointed_at: string;
  expires_at?: string;
  is_active: boolean;
  member_name?: string;
}

export interface CouncilMeeting {
  id: string;
  family_id: string;
  title: string;
  meeting_date: string;
  notes?: string;
  decisions?: any[];
  created_by?: string;
  created_at: string;
}

export interface CouncilDecision {
  id: string;
  family_id: string;
  meeting_id?: string;
  title: string;
  description?: string;
  decision_date: string;
  implemented: boolean;
  implemented_at?: string;
  created_by?: string;
  created_at: string;
  meeting_title?: string;
}

export interface PreservationTask {
  id: string;
  family_id: string;
  task_type: string;
  title: string;
  description?: string;
  assigned_to?: string;
  assigned_to_role?: string;
  status: string;
  priority: string;
  created_by?: string;
  created_at: string;
  completed_at?: string;
  content_type?: string;
  content_id?: string;
  assignee_name?: string;
}

export interface SuccessionPlan {
  id: string;
  family_id: string;
  role_type: string;
  current_holder_id?: string;
  successor_id?: string;
  branch_id?: string;
  notes?: string;
  effective_date?: string;
  created_at: string;
  updated_at: string;
  current_holder_name?: string;
  successor_name?: string;
  branch_name?: string;
}

export interface DataQualityAlert {
  id: string;
  family_id: string;
  alert_type: string;
  severity: string;
  title: string;
  description?: string;
  content_type?: string;
  content_id?: string;
  resolved: boolean;
  resolved_at?: string;
  created_at: string;
}

export interface VerificationStats {
  total_records: number;
  draft: number;
  submitted: number;
  verified: number;
  historical_claim: number;
  archived: number;
}

export interface PreservationHealth {
  verified_records: number;
  unverified_records: number;
  missing_metadata_count: number;
  incomplete_branches: number;
  missing_stories: number;
  unarchived_photos: number;
  total_members: number;
  total_documents: number;
  documents_with_tags: number;
  members_with_bio: number;
  branch_compliance_pct: number;
}

export interface GovernanceDashboard {
  pending_reviews: ReviewQueueItem[];
  pending_review_count: number;
  verification_stats: VerificationStats;
  preservation_health: PreservationHealth;
  outstanding_tasks: PreservationTask[];
  outstanding_task_count: number;
  custodian_count: number;
  active_custodians: HeritageCustodian[];
  data_quality_alerts: DataQualityAlert[];
  data_quality_alert_count: number;
  duplicate_count: number;
  council_member_count: number;
  succession_plan_count: number;
  branch_compliance?: any;
  governance_score: number;
}

export interface ViewerGovernance {
  your_roles: FamilyRole[];
  your_custodianships: HeritageCustodian[];
  your_council_memberships: CouncilMember[];
  your_tasks: PreservationTask[];
  your_pending_reviews: ReviewQueueItem[];
  your_contributions: number;
  your_branch_responsibilities: { branch_id: string; branch_name: string; branch_role: string }[];
}
