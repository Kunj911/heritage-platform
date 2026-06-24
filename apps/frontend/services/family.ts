import { apiClient } from "../lib/api-client";
import {
  Family,
  FamilyMember,
  FamilyTradition,
  FamilyStory,
  FamilyMigration,
  FamilyRecipe,
  FamilyOccupation,
  FamilyFestival,
  FamilyHeirloom,
  FamilyBusiness,
  FamilyEvent,
  ArchiveDocument,
  FamilyAlbum,
  AlbumItem,
  TimelineEvent,
  TimelineEntry,
  FamilyMilestone,
  MasterTimeline,
  LifeJourney,
  TimelineWidget,
  FamilyEventExtended,
  EventGuest,
  EventDiscussion,
  EventTask,
  EventBudgetItem,
  EventMedia,
  EventAnnouncement,
  BranchParticipation,
  EventArchive,
  CalendarEntry,
  EventDetail,
  EventCenter,
  CalendarData,
  FamilyBranch,
  BranchMember,
  BranchMigration,
  BranchAchievement,
  BranchTimelineEvent,
  BranchMedia,
  BranchDocument,
  BranchHeritageScore,
  BranchDashboard,
  BranchHierarchyNode,
  BranchInsights,
  BranchContributions,
  ViewerBranchContext,
  BranchSearchResult,
  HeritageAnalytics,
  HeritageOverview,
  FamilyGrowth,
  MigrationAnalytics,
  PreservationScore,
  MissingHeritage,
  ContributionSummary,
  BranchAnalytics,
  TimelineAnalytics,
  ArchiveHealth,
  EventAnalytics,
  TraditionAnalytics,
  GeographyDashboard,
  MemberEngagement,
  AnalyticsGoal,
  Recommendation,
  ViewerDashboard,
  FamilyRole,
  VerificationRecord,
  ReviewQueueItem,
  SourceAttribution,
  RevisionHistory,
  HeritageCustodian,
  DuplicateFlag,
  FamilyConstitution,
  CouncilMember,
  CouncilMeeting,
  CouncilDecision,
  PreservationTask,
  SuccessionPlan,
  DataQualityAlert,
  GovernanceDashboard,
  ViewerGovernance,
  PreservationHealth,
} from "../types";

export const familyService = {
  // Families
  getFamilies: async (): Promise<Family[]> =>
    apiClient.get<Family[]>("/families"),

  getFamily: async (id: string): Promise<Family> =>
    apiClient.get<Family>(`/families/${id}`),

  createFamily: async (payload: Partial<Family>): Promise<Family> =>
    apiClient.post<Family>("/families", payload),

  updateFamily: async (id: string, payload: Partial<Family>): Promise<Family> =>
    apiClient.patch<Family>(`/families/${id}`, payload),

  deleteFamily: async (id: string): Promise<void> =>
    apiClient.delete<void>(`/families/${id}`),

  // Members
  getMembers: async (familyId: string): Promise<FamilyMember[]> =>
    apiClient.get<FamilyMember[]>(`/families/${familyId}/members`),

  addMember: async (familyId: string, payload: Partial<FamilyMember>): Promise<FamilyMember> =>
    apiClient.post<FamilyMember>(`/families/${familyId}/members`, payload),

  // Traditions
  getTraditions: async (familyId: string, category?: string): Promise<FamilyTradition[]> =>
    apiClient.get<FamilyTradition[]>(`/families/${familyId}/traditions`, {
      params: category ? { category } : {},
    }),

  addTradition: async (familyId: string, payload: Partial<FamilyTradition>): Promise<FamilyTradition> =>
    apiClient.post<FamilyTradition>(`/families/${familyId}/traditions`, payload),

  // Stories
  getStories: async (familyId: string, storyType?: string): Promise<FamilyStory[]> =>
    apiClient.get<FamilyStory[]>(`/families/${familyId}/stories`, {
      params: storyType ? { story_type: storyType } : {},
    }),

  addStory: async (familyId: string, payload: Partial<FamilyStory>): Promise<FamilyStory> =>
    apiClient.post<FamilyStory>(`/families/${familyId}/stories`, payload),

  // Migrations
  getMigrations: async (familyId: string): Promise<FamilyMigration[]> =>
    apiClient.get<FamilyMigration[]>(`/families/${familyId}/migrations`),

  addMigration: async (familyId: string, payload: Partial<FamilyMigration>): Promise<FamilyMigration> =>
    apiClient.post<FamilyMigration>(`/families/${familyId}/migrations`, payload),

  // Recipes
  getRecipes: async (familyId: string): Promise<FamilyRecipe[]> =>
    apiClient.get<FamilyRecipe[]>(`/families/${familyId}/recipes`),

  addRecipe: async (familyId: string, payload: Partial<FamilyRecipe>): Promise<FamilyRecipe> =>
    apiClient.post<FamilyRecipe>(`/families/${familyId}/recipes`, payload),

  // Occupations
  getOccupations: async (familyId: string): Promise<FamilyOccupation[]> =>
    apiClient.get<FamilyOccupation[]>(`/families/${familyId}/occupations`),

  addOccupation: async (familyId: string, payload: Partial<FamilyOccupation>): Promise<FamilyOccupation> =>
    apiClient.post<FamilyOccupation>(`/families/${familyId}/occupations`, payload),

  // Festivals
  getFestivals: async (familyId: string): Promise<FamilyFestival[]> =>
    apiClient.get<FamilyFestival[]>(`/families/${familyId}/festivals`),

  addFestival: async (familyId: string, payload: Partial<FamilyFestival>): Promise<FamilyFestival> =>
    apiClient.post<FamilyFestival>(`/families/${familyId}/festivals`, payload),

  // Heirlooms
  getHeirlooms: async (familyId: string): Promise<FamilyHeirloom[]> =>
    apiClient.get<FamilyHeirloom[]>(`/families/${familyId}/heirlooms`),

  addHeirloom: async (familyId: string, payload: Partial<FamilyHeirloom>): Promise<FamilyHeirloom> =>
    apiClient.post<FamilyHeirloom>(`/families/${familyId}/heirlooms`, payload),

  // Businesses
  getBusinesses: async (familyId: string): Promise<FamilyBusiness[]> =>
    apiClient.get<FamilyBusiness[]>(`/families/${familyId}/businesses`),

  addBusiness: async (familyId: string, payload: Partial<FamilyBusiness>): Promise<FamilyBusiness> =>
    apiClient.post<FamilyBusiness>(`/families/${familyId}/businesses`, payload),

  // Events
  getEvents: async (familyId: string): Promise<FamilyEvent[]> =>
    apiClient.get<FamilyEvent[]>(`/families/${familyId}/events`),

  addEvent: async (familyId: string, payload: Partial<FamilyEvent>): Promise<FamilyEvent> =>
    apiClient.post<FamilyEvent>(`/families/${familyId}/events`, payload),

  // Archive Documents
  getArchiveDocuments: async (familyId: string, documentType?: string): Promise<ArchiveDocument[]> =>
    apiClient.get<ArchiveDocument[]>(`/families/${familyId}/archive`, {
      params: documentType ? { document_type: documentType } : {},
    }),

  addArchiveDocument: async (familyId: string, payload: Partial<ArchiveDocument>): Promise<ArchiveDocument> =>
    apiClient.post<ArchiveDocument>(`/families/${familyId}/archive`, payload),

  // Albums
  getAlbums: async (familyId: string): Promise<FamilyAlbum[]> =>
    apiClient.get<FamilyAlbum[]>(`/families/${familyId}/albums`),

  addAlbum: async (familyId: string, payload: Partial<FamilyAlbum>): Promise<FamilyAlbum> =>
    apiClient.post<FamilyAlbum>(`/families/${familyId}/albums`, payload),

  // Dashboard
  getHeritageDashboard: async (familyId: string): Promise<any> =>
    apiClient.get<any>(`/families/${familyId}/heritage/dashboard`),

  // Heritage Search
  searchHeritage: async (familyId: string, query: string): Promise<any> =>
    apiClient.get<any>(`/families/${familyId}/heritage/search`, { params: { q: query } }),

  // Featured stories
  getFeaturedStories: async (familyId: string): Promise<FamilyStory[]> =>
    apiClient.get<FamilyStory[]>(`/families/${familyId}/stories/featured`),

  // Story types
  getStoryTypes: async (familyId: string): Promise<string[]> =>
    apiClient.get<string[]>(`/families/${familyId}/stories/types`),

  // Timeline Events CRUD
  getTimelineEvents: async (familyId: string): Promise<TimelineEvent[]> =>
    apiClient.get<TimelineEvent[]>(`/families/${familyId}/timeline`),

  getTimelineEvent: async (familyId: string, eventId: string): Promise<TimelineEvent> =>
    apiClient.get<TimelineEvent>(`/families/${familyId}/timeline/${eventId}`),

  addTimelineEvent: async (familyId: string, payload: Partial<TimelineEvent>): Promise<TimelineEvent> =>
    apiClient.post<TimelineEvent>(`/families/${familyId}/timeline`, payload),

  updateTimelineEvent: async (familyId: string, eventId: string, payload: Partial<TimelineEvent>): Promise<TimelineEvent> =>
    apiClient.put<TimelineEvent>(`/families/${familyId}/timeline/${eventId}`, payload),

  deleteTimelineEvent: async (familyId: string, eventId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/timeline/${eventId}`),

  // Master Timeline (aggregated)
  getMasterTimeline: async (familyId: string, params?: { event_type?: string; year?: number; decade?: number }): Promise<MasterTimeline> =>
    apiClient.get<MasterTimeline>(`/families/${familyId}/timeline`, { params }),

  // Timeline Search
  searchTimeline: async (familyId: string, query: string): Promise<TimelineEntry[]> =>
    apiClient.get<TimelineEntry[]>(`/families/${familyId}/timeline/search`, { params: { q: query } }),

  // Life Journey
  getLifeJourney: async (familyId: string, memberId: string): Promise<LifeJourney> =>
    apiClient.get<LifeJourney>(`/families/${familyId}/members/${memberId}/journey`),

  // Family Growth
  getFamilyGrowth: async (familyId: string): Promise<FamilyGrowth> =>
    apiClient.get<FamilyGrowth>(`/families/${familyId}/growth`),

  // Timeline Dashboard Widget
  getTimelineWidget: async (familyId: string): Promise<TimelineWidget> =>
    apiClient.get<TimelineWidget>(`/families/${familyId}/timeline/widget`),

  // Milestones
  getMilestones: async (familyId: string): Promise<FamilyMilestone[]> =>
    apiClient.get<FamilyMilestone[]>(`/families/${familyId}/milestones`),

  addMilestone: async (familyId: string, payload: Partial<FamilyMilestone>): Promise<FamilyMilestone> =>
    apiClient.post<FamilyMilestone>(`/families/${familyId}/milestones`, payload),

  // Contributions
  getContributions: async (familyId: string): Promise<any[]> =>
    apiClient.get<any[]>(`/families/${familyId}/contributions`),

  // ---- Sprint 6 - Event Management ----

  // Events Center
  getEventCenter: async (familyId: string): Promise<EventCenter> =>
    apiClient.get<EventCenter>(`/families/${familyId}/events/center`),

  // Events CRUD
  getEventsExtended: async (familyId: string, params?: { status?: string; event_type?: string }): Promise<FamilyEventExtended[]> =>
    apiClient.get<FamilyEventExtended[]>(`/families/${familyId}/events`, { params }),

  getEventDetail: async (eventId: string): Promise<EventDetail> =>
    apiClient.get<EventDetail>(`/events/${eventId}`),

  addEventExtended: async (familyId: string, payload: Partial<FamilyEventExtended>): Promise<FamilyEventExtended> =>
    apiClient.post<FamilyEventExtended>(`/families/${familyId}/events`, payload),

  updateEventExtended: async (eventId: string, payload: Partial<FamilyEventExtended>): Promise<FamilyEventExtended> =>
    apiClient.put<FamilyEventExtended>(`/events/${eventId}`, payload),

  deleteEventExtended: async (eventId: string): Promise<void> =>
    apiClient.delete<void>(`/events/${eventId}`),

  searchEvents: async (familyId: string, query: string): Promise<FamilyEventExtended[]> =>
    apiClient.get<FamilyEventExtended[]>(`/families/${familyId}/events/search`, { params: { q: query } }),

  // Event Guests / RSVP
  getEventGuests: async (eventId: string, rsvpStatus?: string): Promise<EventGuest[]> =>
    apiClient.get<EventGuest[]>(`/events/${eventId}/guests`, { params: rsvpStatus ? { rsvp_status: rsvpStatus } : {} }),

  addEventGuest: async (eventId: string, payload: Partial<EventGuest>): Promise<EventGuest> =>
    apiClient.post<EventGuest>(`/events/${eventId}/guests`, payload),

  bulkInviteGuests: async (eventId: string, memberIds: string[], invitedVia: string = "notification"): Promise<EventGuest[]> =>
    apiClient.post<EventGuest[]>(`/events/${eventId}/guests/bulk`, memberIds, { params: { invited_via: invitedVia } }),

  updateEventGuest: async (guestId: string, payload: Partial<EventGuest>): Promise<EventGuest> =>
    apiClient.put<EventGuest>(`/events/guests/${guestId}`, payload),

  removeEventGuest: async (guestId: string): Promise<void> =>
    apiClient.delete<void>(`/events/guests/${guestId}`),

  getGuestSummary: async (eventId: string): Promise<any> =>
    apiClient.get<any>(`/events/${eventId}/guests/summary`),

  // Event Discussions
  getEventDiscussions: async (eventId: string): Promise<EventDiscussion[]> =>
    apiClient.get<EventDiscussion[]>(`/events/${eventId}/discussions`),

  addEventDiscussion: async (eventId: string, payload: { content: string; parent_id?: string }): Promise<EventDiscussion> =>
    apiClient.post<EventDiscussion>(`/events/${eventId}/discussions`, payload),

  deleteEventDiscussion: async (discussionId: string): Promise<void> =>
    apiClient.delete<void>(`/events/discussions/${discussionId}`),

  // Event Tasks
  getEventTasks: async (eventId: string, status?: string): Promise<EventTask[]> =>
    apiClient.get<EventTask[]>(`/events/${eventId}/tasks`, { params: status ? { status } : {} }),

  addEventTask: async (eventId: string, payload: Partial<EventTask>): Promise<EventTask> =>
    apiClient.post<EventTask>(`/events/${eventId}/tasks`, payload),

  updateEventTask: async (taskId: string, payload: Partial<EventTask>): Promise<EventTask> =>
    apiClient.put<EventTask>(`/events/tasks/${taskId}`, payload),

  deleteEventTask: async (taskId: string): Promise<void> =>
    apiClient.delete<void>(`/events/tasks/${taskId}`),

  // Event Budget
  getEventBudget: async (eventId: string): Promise<EventBudgetItem[]> =>
    apiClient.get<EventBudgetItem[]>(`/events/${eventId}/budget`),

  getBudgetSummary: async (eventId: string): Promise<any> =>
    apiClient.get<any>(`/events/${eventId}/budget/summary`),

  addBudgetItem: async (eventId: string, payload: Partial<EventBudgetItem>): Promise<EventBudgetItem> =>
    apiClient.post<EventBudgetItem>(`/events/${eventId}/budget`, payload),

  updateBudgetItem: async (itemId: string, payload: Partial<EventBudgetItem>): Promise<EventBudgetItem> =>
    apiClient.put<EventBudgetItem>(`/events/budget/${itemId}`, payload),

  deleteBudgetItem: async (itemId: string): Promise<void> =>
    apiClient.delete<void>(`/events/budget/${itemId}`),

  // Event Media
  getEventMedia: async (eventId: string, mediaType?: string): Promise<EventMedia[]> =>
    apiClient.get<EventMedia[]>(`/events/${eventId}/media`, { params: mediaType ? { media_type: mediaType } : {} }),

  getMediaSummary: async (eventId: string): Promise<any> =>
    apiClient.get<any>(`/events/${eventId}/media/summary`),

  addEventMedia: async (eventId: string, payload: Partial<EventMedia>): Promise<EventMedia> =>
    apiClient.post<EventMedia>(`/events/${eventId}/media`, payload),

  deleteEventMedia: async (mediaId: string): Promise<void> =>
    apiClient.delete<void>(`/events/media/${mediaId}`),

  // Event Announcements
  getEventAnnouncements: async (eventId: string): Promise<EventAnnouncement[]> =>
    apiClient.get<EventAnnouncement[]>(`/events/${eventId}/announcements`),

  addEventAnnouncement: async (eventId: string, payload: Partial<EventAnnouncement>): Promise<EventAnnouncement> =>
    apiClient.post<EventAnnouncement>(`/events/${eventId}/announcements`, payload),

  deleteEventAnnouncement: async (announcementId: string): Promise<void> =>
    apiClient.delete<void>(`/events/announcements/${announcementId}`),

  // Branch Participation
  getBranchParticipations: async (eventId: string): Promise<BranchParticipation[]> =>
    apiClient.get<BranchParticipation[]>(`/events/${eventId}/branches`),

  addBranchParticipation: async (eventId: string, payload: Partial<BranchParticipation>): Promise<BranchParticipation> =>
    apiClient.post<BranchParticipation>(`/events/${eventId}/branches`, payload),

  updateBranchParticipation: async (participationId: string, payload: Partial<BranchParticipation>): Promise<BranchParticipation> =>
    apiClient.put<BranchParticipation>(`/events/branches/${participationId}`, payload),

  removeBranchParticipation: async (participationId: string): Promise<void> =>
    apiClient.delete<void>(`/events/branches/${participationId}`),

  // Event Archive
  getEventArchive: async (eventId: string): Promise<EventArchive | null> =>
    apiClient.get<EventArchive | null>(`/events/${eventId}/archive`),

  createEventArchive: async (eventId: string, payload: Partial<EventArchive>): Promise<EventArchive> =>
    apiClient.post<EventArchive>(`/events/${eventId}/archive`, payload),

  deleteEventArchive: async (archiveId: string): Promise<void> =>
    apiClient.delete<void>(`/events/archive/${archiveId}`),

  // Calendar
  getCalendar: async (familyId: string, params?: { entry_type?: string; year?: number }): Promise<CalendarData> =>
    apiClient.get<CalendarData>(`/families/${familyId}/calendar`, { params }),

  addCalendarEntry: async (familyId: string, payload: Partial<CalendarEntry>): Promise<CalendarEntry> =>
    apiClient.post<CalendarEntry>(`/families/${familyId}/calendar`, payload),

  updateCalendarEntry: async (entryId: string, payload: Partial<CalendarEntry>): Promise<CalendarEntry> =>
    apiClient.put<CalendarEntry>(`/calendar/${entryId}`, payload),

  deleteCalendarEntry: async (entryId: string): Promise<void> =>
    apiClient.delete<void>(`/calendar/${entryId}`),

  generateCalendarEntries: async (familyId: string): Promise<any> =>
    apiClient.post<any>(`/families/${familyId}/calendar/generate`),

  // Reunions
  getReunions: async (familyId: string): Promise<FamilyEventExtended[]> =>
    apiClient.get<FamilyEventExtended[]>(`/families/${familyId}/reunions`),

  // ---- Sprint 7: Branch Intelligence System ----

  // Branches CRUD
  getBranches: async (familyId: string, status?: string): Promise<FamilyBranch[]> =>
    apiClient.get<FamilyBranch[]>(`/families/${familyId}/branches`, {
      params: status ? { status } : {},
    }),

  getBranch: async (familyId: string, branchId: string): Promise<FamilyBranch> =>
    apiClient.get<FamilyBranch>(`/families/${familyId}/branches/${branchId}`),

  createBranch: async (familyId: string, payload: Partial<FamilyBranch>): Promise<FamilyBranch> =>
    apiClient.post<FamilyBranch>(`/families/${familyId}/branches`, payload),

  updateBranch: async (familyId: string, branchId: string, payload: Partial<FamilyBranch>): Promise<FamilyBranch> =>
    apiClient.put<FamilyBranch>(`/families/${familyId}/branches/${branchId}`, payload),

  deleteBranch: async (familyId: string, branchId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/branches/${branchId}`),

  // Branch Hierarchy
  getBranchHierarchy: async (familyId: string, branchId: string): Promise<BranchHierarchyNode> =>
    apiClient.get<BranchHierarchyNode>(`/families/${familyId}/branches/${branchId}/hierarchy`),

  getFullHierarchy: async (familyId: string): Promise<BranchHierarchyNode[]> =>
    apiClient.get<BranchHierarchyNode[]>(`/families/${familyId}/branches/hierarchy`),

  // Branch Search
  searchBranches: async (familyId: string, query: string): Promise<BranchSearchResult> =>
    apiClient.get<BranchSearchResult>(`/families/${familyId}/branches/search`, {
      params: { query },
    }),

  // Branch Members
  getBranchMembers: async (familyId: string, branchId: string): Promise<BranchMember[]> =>
    apiClient.get<BranchMember[]>(`/families/${familyId}/branches/${branchId}/members`),

  addBranchMember: async (familyId: string, branchId: string, payload: Partial<BranchMember>): Promise<BranchMember> =>
    apiClient.post<BranchMember>(`/families/${familyId}/branches/${branchId}/members`, payload),

  removeBranchMember: async (familyId: string, branchId: string, memberLinkId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/branches/${branchId}/members/${memberLinkId}`),

  // Branch Timeline
  getBranchTimeline: async (familyId: string, branchId: string): Promise<BranchTimelineEvent[]> =>
    apiClient.get<BranchTimelineEvent[]>(`/families/${familyId}/branches/${branchId}/timeline`),

  addBranchTimelineEvent: async (familyId: string, branchId: string, payload: Partial<BranchTimelineEvent>): Promise<BranchTimelineEvent> =>
    apiClient.post<BranchTimelineEvent>(`/families/${familyId}/branches/${branchId}/timeline`, payload),

  deleteBranchTimelineEvent: async (familyId: string, branchId: string, eventId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/branches/${branchId}/timeline/${eventId}`),

  // Branch Migrations
  getBranchMigrations: async (familyId: string, branchId: string): Promise<BranchMigration[]> =>
    apiClient.get<BranchMigration[]>(`/families/${familyId}/branches/${branchId}/migrations`),

  addBranchMigration: async (familyId: string, branchId: string, payload: Partial<BranchMigration>): Promise<BranchMigration> =>
    apiClient.post<BranchMigration>(`/families/${familyId}/branches/${branchId}/migrations`, payload),

  deleteBranchMigration: async (familyId: string, branchId: string, migrationId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/branches/${branchId}/migrations/${migrationId}`),

  // Branch Achievements
  getBranchAchievements: async (familyId: string, branchId: string): Promise<BranchAchievement[]> =>
    apiClient.get<BranchAchievement[]>(`/families/${familyId}/branches/${branchId}/achievements`),

  addBranchAchievement: async (familyId: string, branchId: string, payload: Partial<BranchAchievement>): Promise<BranchAchievement> =>
    apiClient.post<BranchAchievement>(`/families/${familyId}/branches/${branchId}/achievements`, payload),

  deleteBranchAchievement: async (familyId: string, branchId: string, achievementId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/branches/${branchId}/achievements/${achievementId}`),

  // Branch Media
  getBranchMedia: async (familyId: string, branchId: string): Promise<BranchMedia[]> =>
    apiClient.get<BranchMedia[]>(`/families/${familyId}/branches/${branchId}/media`),

  addBranchMedia: async (familyId: string, branchId: string, payload: Partial<BranchMedia>): Promise<BranchMedia> =>
    apiClient.post<BranchMedia>(`/families/${familyId}/branches/${branchId}/media`, payload),

  deleteBranchMedia: async (familyId: string, branchId: string, mediaId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/branches/${branchId}/media/${mediaId}`),

  getBranchMediaSummary: async (familyId: string, branchId: string): Promise<Record<string, number>> =>
    apiClient.get<Record<string, number>>(`/families/${familyId}/branches/${branchId}/media/summary`),

  // Branch Documents
  getBranchDocuments: async (familyId: string, branchId: string): Promise<BranchDocument[]> =>
    apiClient.get<BranchDocument[]>(`/families/${familyId}/branches/${branchId}/documents`),

  addBranchDocument: async (familyId: string, branchId: string, payload: Partial<BranchDocument>): Promise<BranchDocument> =>
    apiClient.post<BranchDocument>(`/families/${familyId}/branches/${branchId}/documents`, payload),

  deleteBranchDocument: async (familyId: string, branchId: string, documentId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/branches/${branchId}/documents/${documentId}`),

  // Branch Heritage Score
  getBranchHeritageScore: async (familyId: string, branchId: string): Promise<BranchHeritageScore> =>
    apiClient.get<BranchHeritageScore>(`/families/${familyId}/branches/${branchId}/heritage-score`),

  calculateBranchHeritageScore: async (familyId: string, branchId: string): Promise<BranchHeritageScore> =>
    apiClient.post<BranchHeritageScore>(`/families/${familyId}/branches/${branchId}/heritage-score/calculate`),

  // Branch Contributions
  getBranchContributions: async (familyId: string, branchId: string): Promise<BranchContributions> =>
    apiClient.get<BranchContributions>(`/families/${familyId}/branches/${branchId}/contributions`),

  // Branch Dashboard
  getBranchDashboard: async (familyId: string, branchId: string): Promise<BranchDashboard> =>
    apiClient.get<BranchDashboard>(`/families/${familyId}/branches/${branchId}/dashboard`),

  // Branch Insights
  getBranchInsights: async (familyId: string): Promise<BranchInsights> =>
    apiClient.get<BranchInsights>(`/families/${familyId}/branches/insights`),

  // Viewer-Centric Branch Context
  getViewerBranchContext: async (familyId: string): Promise<ViewerBranchContext> =>
    apiClient.get<ViewerBranchContext>(`/families/${familyId}/branches/viewer-context`),

  // Branch Family Tree
  getBranchFamilyTree: async (familyId: string, branchId: string): Promise<any> =>
    apiClient.get<any>(`/families/${familyId}/branches/${branchId}/tree`),

  // ---- Sprint 8: Heritage Analytics ----

  getHeritageAnalytics: async (familyId: string): Promise<HeritageAnalytics> =>
    apiClient.get<HeritageAnalytics>(`/families/${familyId}/analytics`),

  getHeritageOverview: async (familyId: string): Promise<HeritageOverview> =>
    apiClient.get<HeritageOverview>(`/families/${familyId}/analytics/overview`),

  getFamilyGrowthAnalytics: async (familyId: string): Promise<FamilyGrowth> =>
    apiClient.get<FamilyGrowth>(`/families/${familyId}/analytics/growth`),

  getMigrationAnalytics: async (familyId: string): Promise<MigrationAnalytics> =>
    apiClient.get<MigrationAnalytics>(`/families/${familyId}/analytics/migrations`),

  getPreservationScore: async (familyId: string): Promise<PreservationScore> =>
    apiClient.get<PreservationScore>(`/families/${familyId}/analytics/preservation-score`),

  getMissingHeritage: async (familyId: string): Promise<MissingHeritage> =>
    apiClient.get<MissingHeritage>(`/families/${familyId}/analytics/missing-heritage`),

  getContributionAnalytics: async (familyId: string): Promise<ContributionSummary> =>
    apiClient.get<ContributionSummary>(`/families/${familyId}/analytics/contributions`),

  getBranchAnalytics: async (familyId: string): Promise<BranchAnalytics> =>
    apiClient.get<BranchAnalytics>(`/families/${familyId}/analytics/branches`),

  getTimelineAnalytics: async (familyId: string): Promise<TimelineAnalytics> =>
    apiClient.get<TimelineAnalytics>(`/families/${familyId}/analytics/timeline`),

  getArchiveHealth: async (familyId: string): Promise<ArchiveHealth> =>
    apiClient.get<ArchiveHealth>(`/families/${familyId}/analytics/archive-health`),

  getEventAnalytics: async (familyId: string): Promise<EventAnalytics> =>
    apiClient.get<EventAnalytics>(`/families/${familyId}/analytics/events`),

  getTraditionAnalytics: async (familyId: string): Promise<TraditionAnalytics> =>
    apiClient.get<TraditionAnalytics>(`/families/${familyId}/analytics/traditions`),

  getGeographyAnalytics: async (familyId: string): Promise<GeographyDashboard> =>
    apiClient.get<GeographyDashboard>(`/families/${familyId}/analytics/geography`),

  getMemberEngagement: async (familyId: string): Promise<MemberEngagement> =>
    apiClient.get<MemberEngagement>(`/families/${familyId}/analytics/engagement`),

  // Analytics Goals
  getAnalyticsGoals: async (familyId: string): Promise<AnalyticsGoal[]> =>
    apiClient.get<AnalyticsGoal[]>(`/families/${familyId}/analytics/goals`),

  createAnalyticsGoal: async (familyId: string, payload: Partial<AnalyticsGoal>): Promise<AnalyticsGoal> =>
    apiClient.post<AnalyticsGoal>(`/families/${familyId}/analytics/goals`, payload),

  updateAnalyticsGoal: async (familyId: string, goalId: string, payload: Partial<AnalyticsGoal>): Promise<AnalyticsGoal> =>
    apiClient.put<AnalyticsGoal>(`/families/${familyId}/analytics/goals/${goalId}`, payload),

  deleteAnalyticsGoal: async (familyId: string, goalId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/analytics/goals/${goalId}`),

  // Recommendations
  getRecommendations: async (familyId: string): Promise<Recommendation[]> =>
    apiClient.get<Recommendation[]>(`/families/${familyId}/analytics/recommendations`),

  // Viewer Dashboard
  getViewerDashboard: async (familyId: string): Promise<ViewerDashboard> =>
    apiClient.get<ViewerDashboard>(`/families/${familyId}/analytics/viewer-dashboard`),

  // ---- Sprint 9: Governance ----

  // Roles
  getFamilyRoles: async (familyId: string): Promise<FamilyRole[]> =>
    apiClient.get<FamilyRole[]>(`/families/${familyId}/governance/roles`),

  assignFamilyRole: async (familyId: string, payload: Partial<FamilyRole>): Promise<FamilyRole> =>
    apiClient.post<FamilyRole>(`/families/${familyId}/governance/roles`, payload),

  updateFamilyRole: async (familyId: string, roleId: string, payload: Partial<FamilyRole>): Promise<FamilyRole> =>
    apiClient.put<FamilyRole>(`/families/${familyId}/governance/roles/${roleId}`, payload),

  removeFamilyRole: async (familyId: string, roleId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/governance/roles/${roleId}`),

  // Verification
  getVerificationStatus: async (familyId: string, contentType: string, contentId: string): Promise<VerificationRecord> =>
    apiClient.get<VerificationRecord>(`/families/${familyId}/governance/verification/${contentType}/${contentId}`),

  submitForReview: async (familyId: string, payload: { content_type: string; content_id: string }): Promise<VerificationRecord> =>
    apiClient.post<VerificationRecord>(`/families/${familyId}/governance/verification/submit`, payload),

  verifyContent: async (familyId: string, payload: { content_type: string; content_id: string; verification_notes?: string; supporting_evidence?: string }): Promise<VerificationRecord> =>
    apiClient.post<VerificationRecord>(`/families/${familyId}/governance/verification/verify`, payload),

  archiveContent: async (familyId: string, payload: { content_type: string; content_id: string; verification_notes?: string }): Promise<VerificationRecord> =>
    apiClient.post<VerificationRecord>(`/families/${familyId}/governance/verification/archive`, payload),

  markHistoricalClaim: async (familyId: string, payload: { content_type: string; content_id: string; supporting_evidence?: string; verification_notes?: string }): Promise<VerificationRecord> =>
    apiClient.post<VerificationRecord>(`/families/${familyId}/governance/verification/historical-claim`, payload),

  // Source Attribution
  getSourceAttribution: async (familyId: string, contentType: string, contentId: string): Promise<SourceAttribution> =>
    apiClient.get<SourceAttribution>(`/families/${familyId}/governance/attribution/${contentType}/${contentId}`),

  // Review Queue
  getReviewQueue: async (familyId: string, contentType?: string): Promise<ReviewQueueItem[]> =>
    apiClient.get<ReviewQueueItem[]>(`/families/${familyId}/governance/review-queue${contentType ? `?content_type=${contentType}` : ''}`),

  getReviewQueueCounts: async (familyId: string): Promise<Record<string, number>> =>
    apiClient.get<Record<string, number>>(`/families/${familyId}/governance/review-queue/counts`),

  // Revision History
  getRevisionHistory: async (familyId: string, contentType: string, contentId: string): Promise<RevisionHistory[]> =>
    apiClient.get<RevisionHistory[]>(`/families/${familyId}/governance/revisions/${contentType}/${contentId}`),

  // Duplicates
  getDuplicateFlags: async (familyId: string, status?: string): Promise<DuplicateFlag[]> =>
    apiClient.get<DuplicateFlag[]>(`/families/${familyId}/governance/duplicates${status ? `?status=${status}` : ''}`),

  detectDuplicates: async (familyId: string, contentType: string): Promise<DuplicateFlag[]> =>
    apiClient.post<DuplicateFlag[]>(`/families/${familyId}/governance/duplicates/detect?content_type=${contentType}`),

  resolveDuplicate: async (familyId: string, flagId: string, payload: { action: string; merge_into_id?: string }): Promise<DuplicateFlag> =>
    apiClient.post<DuplicateFlag>(`/families/${familyId}/governance/duplicates/${flagId}/resolve`, payload),

  // Custodians
  getCustodians: async (familyId: string): Promise<HeritageCustodian[]> =>
    apiClient.get<HeritageCustodian[]>(`/families/${familyId}/governance/custodians`),

  assignCustodian: async (familyId: string, payload: Partial<HeritageCustodian>): Promise<HeritageCustodian> =>
    apiClient.post<HeritageCustodian>(`/families/${familyId}/governance/custodians`, payload),

  updateCustodian: async (familyId: string, custodianId: string, payload: Partial<HeritageCustodian>): Promise<HeritageCustodian> =>
    apiClient.put<HeritageCustodian>(`/families/${familyId}/governance/custodians/${custodianId}`, payload),

  removeCustodian: async (familyId: string, custodianId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/governance/custodians/${custodianId}`),

  // Preservation Health
  getPreservationHealth: async (familyId: string): Promise<PreservationHealth> =>
    apiClient.get<PreservationHealth>(`/families/${familyId}/governance/preservation-health`),

  // Constitution
  getConstitution: async (familyId: string): Promise<FamilyConstitution> =>
    apiClient.get<FamilyConstitution>(`/families/${familyId}/governance/constitution`),

  createConstitution: async (familyId: string, payload: Partial<FamilyConstitution>): Promise<FamilyConstitution> =>
    apiClient.post<FamilyConstitution>(`/families/${familyId}/governance/constitution`, payload),

  updateConstitution: async (familyId: string, payload: Partial<FamilyConstitution>): Promise<FamilyConstitution> =>
    apiClient.put<FamilyConstitution>(`/families/${familyId}/governance/constitution`, payload),

  // Council
  getCouncilMembers: async (familyId: string): Promise<CouncilMember[]> =>
    apiClient.get<CouncilMember[]>(`/families/${familyId}/governance/council/members`),

  addCouncilMember: async (familyId: string, payload: Partial<CouncilMember>): Promise<CouncilMember> =>
    apiClient.post<CouncilMember>(`/families/${familyId}/governance/council/members`, payload),

  removeCouncilMember: async (familyId: string, memberId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/governance/council/members/${memberId}`),

  getCouncilMeetings: async (familyId: string): Promise<CouncilMeeting[]> =>
    apiClient.get<CouncilMeeting[]>(`/families/${familyId}/governance/council/meetings`),

  createCouncilMeeting: async (familyId: string, payload: Partial<CouncilMeeting>): Promise<CouncilMeeting> =>
    apiClient.post<CouncilMeeting>(`/families/${familyId}/governance/council/meetings`, payload),

  getCouncilDecisions: async (familyId: string, meetingId?: string): Promise<CouncilDecision[]> =>
    apiClient.get<CouncilDecision[]>(`/families/${familyId}/governance/council/decisions${meetingId ? `?meeting_id=${meetingId}` : ''}`),

  createCouncilDecision: async (familyId: string, payload: Partial<CouncilDecision>): Promise<CouncilDecision> =>
    apiClient.post<CouncilDecision>(`/families/${familyId}/governance/council/decisions`, payload),

  implementDecision: async (familyId: string, decisionId: string): Promise<CouncilDecision> =>
    apiClient.post<CouncilDecision>(`/families/${familyId}/governance/council/decisions/${decisionId}/implement`),

  // Tasks
  getPreservationTasks: async (familyId: string, status?: string): Promise<PreservationTask[]> =>
    apiClient.get<PreservationTask[]>(`/families/${familyId}/governance/tasks${status ? `?status=${status}` : ''}`),

  createPreservationTask: async (familyId: string, payload: Partial<PreservationTask>): Promise<PreservationTask> =>
    apiClient.post<PreservationTask>(`/families/${familyId}/governance/tasks`, payload),

  updatePreservationTask: async (familyId: string, taskId: string, payload: Partial<PreservationTask>): Promise<PreservationTask> =>
    apiClient.put<PreservationTask>(`/families/${familyId}/governance/tasks/${taskId}`, payload),

  generatePreservationTasks: async (familyId: string): Promise<PreservationTask[]> =>
    apiClient.post<PreservationTask[]>(`/families/${familyId}/governance/tasks/generate`),

  // Data Quality
  getDataQualityAlerts: async (familyId: string, resolved?: boolean): Promise<DataQualityAlert[]> =>
    apiClient.get<DataQualityAlert[]>(`/families/${familyId}/governance/data-quality${resolved !== undefined ? `?resolved=${resolved}` : ''}`),

  checkDataQuality: async (familyId: string): Promise<DataQualityAlert[]> =>
    apiClient.post<DataQualityAlert[]>(`/families/${familyId}/governance/data-quality/check`),

  resolveDataQualityAlert: async (familyId: string, alertId: string): Promise<void> =>
    apiClient.post<void>(`/families/${familyId}/governance/data-quality/${alertId}/resolve`),

  // Succession Plans
  getSuccessionPlans: async (familyId: string): Promise<SuccessionPlan[]> =>
    apiClient.get<SuccessionPlan[]>(`/families/${familyId}/governance/succession`),

  createSuccessionPlan: async (familyId: string, payload: Partial<SuccessionPlan>): Promise<SuccessionPlan> =>
    apiClient.post<SuccessionPlan>(`/families/${familyId}/governance/succession`, payload),

  updateSuccessionPlan: async (familyId: string, planId: string, payload: Partial<SuccessionPlan>): Promise<SuccessionPlan> =>
    apiClient.put<SuccessionPlan>(`/families/${familyId}/governance/succession/${planId}`, payload),

  deleteSuccessionPlan: async (familyId: string, planId: string): Promise<void> =>
    apiClient.delete<void>(`/families/${familyId}/governance/succession/${planId}`),

  // Dashboard
  getGovernanceDashboard: async (familyId: string): Promise<GovernanceDashboard> =>
    apiClient.get<GovernanceDashboard>(`/families/${familyId}/governance/dashboard`),

  getViewerGovernance: async (familyId: string): Promise<ViewerGovernance> =>
    apiClient.get<ViewerGovernance>(`/families/${familyId}/governance/my-dashboard`),
};
