import React, { useState, useEffect } from "react";
import { Toaster } from 'react-hot-toast';
import { Button } from "./components/ui/button";
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "./components/ui/tabs";
import { Card } from "./components/ui/card";
import { getEventImage } from "./utils/eventImageMapper";
import { Input } from "./components/ui/input";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "./components/ui/dropdown-menu";
import {
  User,
  LogIn,
  LogOut,
  Plus,
  Settings,
} from "lucide-react";
import { EventAIPage } from "./components/EventAIPage";
import { SchedulePage } from "./components/SchedulePage";
import { VendorMarketplacePage } from "./components/VendorMarketplacePage";
import { SingleEventPage } from "./components/SingleEventPage";
import { LoginPage } from "./components/LoginPage";
import { PreferencesPage } from "./components/PreferencesPage";
import { PasswordResetPage } from "./components/PasswordResetPage";
import { ColorfulEventAIIcon } from "./components/ColorfulEventAIIcon";
import { ColorfulScheduleIcon } from "./components/ColorfulScheduleIcon";
import { ColorfulVendorIcon } from "./components/ColorfulVendorIcon";
import { EventSenseLogo } from "./components/EventSenseLogo";
import { useAuth } from "./hooks/useAuth";
import { logOut, getCurrentUserToken } from "./services/authService";
import { EventChecklist, EventService, EventExtractResponse } from "./services/eventService";
import { templates } from "./data/templates";
import { TemplateEventPage } from "./components/TemplateEventPage";

type PageType =
  | "home"
  | "event-ai"
  | "schedule"
  | "vendors"
  | "event"
  | "template-event"
  | "login"
  | "preferences"
  | "password-reset";

export default function App() {
  const [currentPage, setCurrentPage] =
    useState("home");

  // Check for Firebase password reset URL on mount
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const mode = urlParams.get('mode');
    
    if (mode === 'resetPassword') {
      setCurrentPage('password-reset');
    }
  }, []);
  const [selectedEventId, setSelectedEventId] = useState(undefined);
  const [selectedEventData, setSelectedEventData] = useState(undefined);
  const [selectedChecklist, setSelectedChecklist] = useState(undefined);
  const { user, loading } = useAuth();

  // State for user events
  const [userEvents, setUserEvents] = useState<EventExtractResponse[]>([]);
  const [plannedEvents, setPlannedEvents] = useState<EventExtractResponse[]>([]);
  const [pastEvents, setPastEvents] = useState<EventExtractResponse[]>([]);
  const [eventsLoading, setEventsLoading] = useState(false);

  // Function to fetch user events
  const fetchUserEvents = async () => {
    if (!user) {
      setUserEvents([]);
      setPlannedEvents([]);
      setPastEvents([]);
      return;
    }

    setEventsLoading(true);
    try {
      const token = await getCurrentUserToken();
      if (!token) {
        console.error('No auth token available');
        return;
      }

      console.log('Fetching events for user...');
      const response = await EventService.getUserEvents(token);
      console.log('Events response:', response);
      const events = response.events;
      setUserEvents(events);
      console.log('Total events fetched:', events.length);

      // Sort events into planned (future) and past
      const now = new Date();
      const planned: EventExtractResponse[] = [];
      const past: EventExtractResponse[] = [];

      events.forEach((event) => {
        // Check if event has start_time
        if (!event.start_time || !event.start_time.value) {
          console.warn('Event missing start_time:', event);
          // If no start time, add to past events by default
          past.push(event);
          return;
        }

        const eventStartTime = new Date(event.start_time.value);
        // console.log(`Event: ${event.name}, Start: ${eventStartTime}, Now: ${now}, Future: ${eventStartTime > now}`);
        console.log(`Event: ${event.name}, id: ${event.event_id}`);
        if (eventStartTime > now) {
          planned.push(event);
        } else {
          past.push(event);
        }
      });

      // Sort planned events by date (earliest first - left to right)
      planned.sort((a, b) => {
        const dateA = new Date(a.start_time.value).getTime();
        const dateB = new Date(b.start_time.value).getTime();
        return dateA - dateB;
      });

      // Sort past events by date (most recent first - left to right)
      past.sort((a, b) => {
        const dateA = new Date(a.start_time.value).getTime();
        const dateB = new Date(b.start_time.value).getTime();
        return dateB - dateA;
      });

      console.log('Planned events:', planned.length);
      console.log('Past events:', past.length);
      setPlannedEvents(planned);
      setPastEvents(past);
    } catch (error) {
      console.error('Failed to fetch user events:', error);
    } finally {
      setEventsLoading(false);
    }
  };

  // Fetch user events when user is authenticated
  useEffect(() => {
    fetchUserEvents();
  }, [user]);

  // Also fetch events when returning to home page after login
  useEffect(() => {
    if (currentPage === 'home' && user && !loading) {
      fetchUserEvents();
    }
  }, [currentPage, user, loading]);

  const placeholderCards = Array.from(
    { length: 6 },
    (_, i) => i + 1,
  );

  const handleNavigate = (page: string, eventId?: string, eventData?: any, checklist?: EventChecklist) => {
    setCurrentPage(page as PageType);

    // Refresh events when navigating to home
    if (page === 'home') {
      fetchUserEvents();
    setSelectedEventId(undefined);
    setSelectedEventData(undefined);
    setSelectedChecklist(undefined);
    }

    // Explicitly set or clear selectedEventId based on whether an argument was provided
    if (typeof eventId !== 'undefined') {
      setSelectedEventId(eventId);
    } else {
      // If no eventId provided, clear selection to avoid stale ids
      setSelectedEventId(undefined);
    }

    // Explicitly set or clear selectedEventData based on whether an argument was provided
    if (typeof eventData !== 'undefined') {
      setSelectedEventData(eventData);
    } else {
      // Clear any stale event data when navigation does not provide new data
      setSelectedEventData(undefined);
    }

    // Explicitly set or clear selectedChecklist based on whether an argument was provided
    if (typeof checklist !== 'undefined') {
      setSelectedChecklist(checklist);
    } else {
      setSelectedChecklist(undefined);
    }
  };

  const handleEventCardClick = (eventId: string) => {
    setSelectedEventId(eventId);
    setCurrentPage("event");
  };

  const handleTemplateClick = (template: any) => {
    // Transform template data to EventExtractResponse format
    const transformedEvent: EventExtractResponse = {
      event_id: template.event.id,
      user_id: user?.uid || '',
      event_creation_time: new Date().toISOString(),
      name: template.event.title,
      description: template.event.description,
      start_time: {
        value: `${template.event.date} ${template.event.time.split(' - ')[0]}`,
        timezone: 'America/Los_Angeles' // Default timezone
      },
      all_day: false,
      duration_minutes: 480, // 8 hours default
      location: {
        raw: template.event.location,
        normalized: {}
      },
      attendees: template.event.attendees || 0
    };

    // Transform tasks to checklist format if available
    const transformedChecklist: EventChecklist | undefined = template.tasks && template.tasks.length > 0 ? {
      checklist_id: `checklist-${template.event.id}`,
      event_id: template.event.id,
      user_id: user?.uid || '',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      items: template.tasks.map((task: any) => ({
        id: task.id,
        title: task.title,
        status: task.status as 'pending' | 'in-progress' | 'completed',
        priority: 'medium' as const,
        due_date: task.dueDate,
        category: 'General',
        assignee: task.assignee
      })),
      timeline: template.schedule?.map((item: any, index: number) => ({
        id: `timeline-${index}`,
        title: item.title,
        start_time: item.time,
        duration_minutes: parseInt(item.duration) || 60,
        category: 'Event'
      })) || [],
      total_tasks: template.tasks.length,
      completed_tasks: template.tasks.filter((t: any) => t.status === 'completed').length,
      progress_percentage: (template.tasks.filter((t: any) => t.status === 'completed').length / template.tasks.length) * 100
    } : undefined;

    setSelectedEventId(template.event.id);
    setSelectedEventData(transformedEvent);
    setSelectedChecklist(transformedChecklist);
    setCurrentPage("template-event");
  };

  const handleSignOut = async () => {
    try {
      await logOut();
      setCurrentPage("home");
    } catch (error) {
      console.error("Error signing out:", error);
    }
  };

  const renderHeader = () => (
    <header className="flex items-center mb-8 px-6 py-6">
      <button
        onClick={() => handleNavigate("home")}
        className="flex items-center gap-3 w-[200px] hover:opacity-80 transition-opacity"
      >
        <EventSenseLogo size={40} />
        <span 
          className="text-2xl font-semibold"
          style={{
            background: "linear-gradient(to right, #0891b2, #6d28d9)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
            backgroundClip: "text"
          }}
        >
          EventSense
        </span>
      </button>

      <nav className="flex-1 flex items-center justify-center gap-10">
        <button
          onClick={() => handleNavigate("event-ai")}
          className="flex items-center gap-2 hover:opacity-80 transition-opacity"
        >
          <ColorfulEventAIIcon size={36} />
          <span style={{ color: "#4c1d95", fontFamily: "Abel, sans-serif", fontSize: "1.375rem" }}>Event AI</span>
        </button>
        <button
          onClick={() => handleNavigate("schedule")}
          className="flex items-center gap-2 hover:opacity-80 transition-opacity"
        >
          <ColorfulScheduleIcon size={36} />
          <span style={{ color: "#4c1d95", fontFamily: "Abel, sans-serif", fontSize: "1.375rem" }}>Schedule</span>
        </button>
        <button
          onClick={() => handleNavigate("vendors")}
          className="flex items-center gap-2 hover:opacity-80 transition-opacity"
        >
          <ColorfulVendorIcon size={36} />
          <span style={{ color: "#4c1d95", fontFamily: "Abel, sans-serif", fontSize: "1.375rem" }}>Vendor Marketplace</span>
        </button>
      </nav>

      <div className="flex items-center justify-end gap-4 w-[200px]">
        {!loading && (
          <>
            {!user ? (
              <Button
                variant="ghost"
                className="flex items-center gap-2 hover:opacity-80 transition-opacity"
                onClick={() => handleNavigate("login")}
                style={{ color: "#4c1d95", fontFamily: "Abel, sans-serif", fontSize: "1.375rem" }}
              >
                <LogIn size={24} />
                login
              </Button>
            ) : (
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <button 
                    className="p-3 rounded-md hover:opacity-80 transition-opacity"
                    style={{ color: "#4c1d95" }}
                  >
                    <User size={24} />
                  </button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-64 bg-white border-2 border-violet-700 p-2">
                  <DropdownMenuLabel className="px-3 py-3">
                    <div className="flex flex-col space-y-1">
                      <p className="text-base font-medium leading-none">
                        {user.displayName || "User"}
                      </p>
                      <p className="text-sm leading-none text-gray-500 mb-4">
                        {user.email}
                      </p>
                    </div>
                  </DropdownMenuLabel>
                  <DropdownMenuSeparator className="my-2" />
                  <DropdownMenuItem onClick={() => handleNavigate("preferences")} className="cursor-pointer px-3 py-3 text-base">
                    <Settings className="mr-3 h-5 w-5" />
                    <span>Preferences</span>
                  </DropdownMenuItem>
                  <DropdownMenuSeparator className="my-2" />
                  <DropdownMenuItem onClick={handleSignOut} className="cursor-pointer px-3 py-3 text-base">
                    <LogOut className="mr-3 h-5 w-5" />
                    <span>Sign Out</span>
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            )}
          </>
        )}
      </div>
    </header>
  );

  const renderHomePage = () => {
  const CARD_HEIGHT = "192px"; // consistent height for all event sections

  const renderTemplatesSection = () => (
    <section>
      <h2 className="mb-4">Templates</h2>
      <div className="flex gap-4 w-full overflow-x-auto pb-2" style={{ minHeight: CARD_HEIGHT }}>
        {templates.map((template) => (
          <Card
            key={`template-${template.event.id}`}
            className="border-2 hover:shadow-lg transition-all cursor-pointer flex-shrink-0 overflow-hidden p-0"
            style={{ borderColor: "#6d28d9", height: CARD_HEIGHT, width: "288px" }}
            onClick={() => handleTemplateClick(template)}
          >
            <div className="w-full h-full flex flex-col">
              <div className="h-2/3 w-full overflow-hidden">
                <img
                  src={template.event.imageUrl}
                  alt={template.event.title}
                  className="w-full h-full object-cover"
                />
              </div>
              <div className="h-1/3 w-full bg-white p-3 flex flex-col justify-center">
                <p className="text-sm font-semibold truncate text-purple-900">
                  {template.event.title}
                </p>
                <p className="text-xs text-gray-500 mt-0.5">{template.event.date}</p>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </section>
  );

  const renderPlannedEventsSection = () => (
    <section>
      <h2 className="mb-4">Planned Events</h2>
      {eventsLoading ? (
        <div className="flex items-center justify-center py-12">
          <p className="text-gray-500">Loading events...</p>
        </div>
      ) : plannedEvents.length === 0 ? (
        <div
          className="flex items-center justify-center"
          style={{ minHeight: CARD_HEIGHT }}
        >
          <p className="italic text-gray-600 text-center">
            You do not have any events yet. Go to Event AI to start!
          </p>
        </div>
      ) : (
        <div className="flex gap-4 w-full overflow-x-auto pb-2" style={{ minHeight: CARD_HEIGHT }}>
          {plannedEvents.map((event) => (
            <Card
              key={event.event_id}
              className="border-2 hover:shadow-lg transition-all cursor-pointer flex-shrink-0 overflow-hidden p-0"
              style={{ borderColor: "#6d28d9", height: CARD_HEIGHT, width: "288px" }}
              onClick={() => handleEventCardClick(event.event_id)}
            >
              <div className="w-full h-full flex flex-col">
                <div className="h-2/3 w-full overflow-hidden">
                  <img
                    src={getEventImage(event.name)}
                    alt={event.name}
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="h-1/3 w-full bg-white p-3 flex flex-col justify-center">
                  <p className="text-sm font-semibold truncate text-purple-900">
                    {event.name}
                  </p>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {new Date(event.start_time.value).toLocaleDateString("en-US", {
                      month: "long",
                      day: "numeric",
                      year: "numeric"
                    })}
                  </p>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </section>
  );

  const renderPastEventsSection = () => (
    <section>
      <h2 className="mb-4">Past Events</h2>
      {eventsLoading ? (
        <div className="flex items-center justify-center py-12">
          <p className="text-gray-500">Loading events...</p>
        </div>
      ) : pastEvents.length === 0 ? (
        <div
          className="flex items-center justify-center"
          style={{ minHeight: CARD_HEIGHT }}
        >
          <p className="italic text-gray-600 text-center">
            You haven't had any events yet. Once you finish hosting an event, it will show up here!
          </p>
        </div>
      ) : (
        <div className="flex gap-4 w-full overflow-x-auto pb-2" style={{ minHeight: CARD_HEIGHT }}>
          {pastEvents.map((event) => (
            <Card
              key={event.event_id}
              className="border-2 hover:shadow-lg transition-all cursor-pointer flex-shrink-0 overflow-hidden p-0"
              style={{ borderColor: "#6d28d9", height: CARD_HEIGHT, width: "288px" }}
              onClick={() => handleEventCardClick(event.event_id)}
            >
              <div className="w-full h-full flex flex-col">
                <div className="h-2/3 w-full overflow-hidden">
                  <img
                    src={getEventImage(event.name)}
                    alt={event.name}
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="h-1/3 w-full bg-white p-3 flex flex-col justify-center">
                  <p className="text-sm font-semibold truncate text-purple-900">
                    {event.name}
                  </p>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {new Date(event.start_time.value).toLocaleDateString("en-US", {
                      month: "long",
                      day: "numeric",
                      year: "numeric"
                    })}
                  </p>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </section>
  );

  // Change order depending on login state
  const sections = (plannedEvents.length === 0 && pastEvents.length === 0)
    ? [renderTemplatesSection(), renderPlannedEventsSection(), renderPastEventsSection()]
    : [renderPlannedEventsSection(), renderPastEventsSection(), renderTemplatesSection()];

  return (
    <>
      {/* Search Bar */}
      <div className="mb-8">
        <div className="flex justify-center">
          <div
            className="flex items-center bg-white border-2 rounded-full p-2 gap-2 w-full max-w-2xl"
            style={{ borderColor: "#6d28d9" }}
          >
            <Input
              placeholder="Name"
              className="border-none bg-transparent focus-visible:ring-0 px-4"
            />
            <div className="w-px h-6 bg-gray-300"></div>
            <Input
              placeholder="Location"
              className="border-none bg-transparent focus-visible:ring-0 px-4"
            />
            <div className="w-px h-6 bg-gray-300"></div>
            <Input
              placeholder="Date"
              className="border-none bg-transparent focus-visible:ring-0 px-4"
            />
            <Button
              size="icon"
              className="rounded-full flex-shrink-0"
              style={{ backgroundColor: "#0891b2" }}
            >
              <Plus size={16} className="text-white" />
            </Button>
          </div>
        </div>

        <Tabs value="events" className="w-full">
          <div className="hidden">
            <TabsList>
              <TabsTrigger value="events">Events</TabsTrigger>
            </TabsList>
          </div>

          <div className="mt-8">
            <div className="h-px bg-gray-800 mb-8"></div>
            <TabsContent value="events" className="space-y-8">
              {sections}
            </TabsContent>
          </div>
        </Tabs>
      </div>
    </>
  );
};


  const renderCurrentPage = () => {
    switch (currentPage) {
      case "login":
        return <LoginPage onNavigate={handleNavigate} />;
      case "password-reset":
        return <PasswordResetPage onNavigate={handleNavigate} />;
      case "preferences":
        return <PreferencesPage onNavigate={handleNavigate} />;
      case "event-ai":
        return (
          <EventAIPage
            onNavigate={handleNavigate}
            eventId={selectedEventId}
            eventData={selectedEventData}
          />
        );
      case "schedule":
        return <SchedulePage onNavigate={handleNavigate} />;
      case "vendors":
        return (
          <VendorMarketplacePage onNavigate={handleNavigate} eventId= {selectedEventId} eventData={selectedEventData} />
        );
      case "event":
        return (
          <SingleEventPage
            onNavigate={handleNavigate}
            eventId={selectedEventId}
            eventData={selectedEventData}
            checklist={selectedChecklist}
          />
        );
      case "template-event":
        return (
          <TemplateEventPage
            onNavigate={handleNavigate}
            eventId={selectedEventId}
            eventData={selectedEventData}
            checklist={selectedChecklist}
          />
        );
      default:
        return renderHomePage();
    }
  };

  return (
    <div 
      className="min-h-screen p-4"
      style={{ background: "linear-gradient(to bottom, #fffbeb, #ffffff)" }}
    >
      <Toaster position="top-right" />
      {currentPage !== "login" && currentPage !== "preferences" && currentPage !== "password-reset" && renderHeader()}
      {renderCurrentPage()}
    </div>
  );
}