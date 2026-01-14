import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Input } from './ui/input';
import { Textarea } from './ui/textarea';
import { ArrowLeft, Calendar, MapPin, Users, Clock, Edit, Share2, Download, CheckCircle, AlertCircle, Circle, Store, Plus, Star, DollarSign, Loader2, Save, X, Sparkles } from 'lucide-react';
import { Checkbox } from './ui/checkbox';
import { toast } from 'react-hot-toast';
import { EventService, EventExtractResponse, EventChecklist, TimelineEvent, EventSchedule, VendorSuggestionsResponse } from '../services/eventService';
import { useAuth } from '../hooks/useAuth';
import { VendorSuggestionCard } from './VendorSuggestionCard';
import { RegisteredVendorCard } from './RegisteredVendorCard';

interface SingleEventPageProps {
  onNavigate: (page: string) => void;
  eventId?: string;
  eventData?: EventExtractResponse;
  checklist?: EventChecklist;
}

export function SingleEventPage({ onNavigate, eventId, eventData, checklist: initialChecklist }: SingleEventPageProps) {
  const [event, setEvent] = useState(null);
  const [checklist, setChecklist] = useState(initialChecklist || null);
  const [localTasks, setLocalTasks] = useState<any[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editedEvent, setEditedEvent] = useState(null);
  const [editedChecklist, setEditedChecklist] = useState(null);
  const [editedTimeline, setEditedTimeline] = useState<TimelineEvent[] | null>(null);
  const [scheduleDoc, setScheduleDoc] = useState<EventSchedule | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [firebaseAvailable, setFirebaseAvailable] = useState<boolean | null>(null);
  const { user } = useAuth();
  
  // Vendor suggestion states
  const [suggestionsLoading, setSuggestionsLoading] = useState(false);
  const [aiSuggestions, setAiSuggestions] = useState<VendorSuggestionsResponse | null>(null);
  const [showSuggestionMode, setShowSuggestionMode] = useState<'choice' | 'ai-loading' | 'ai-results' | 'manual'>('choice');
  const [registeredVendors, setRegisteredVendors] = useState<any[]>([]);



  useEffect(() => {
    const fetchEvent = async () => {
      // If we have eventData passed from EventAIPage, use it directly
      if (eventData) {
        setEvent(eventData);
        setLoading(false);
        return;
      }
      


      if (!eventId) {
        setError('No event ID provided');
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError(null);
        
        // Get auth token if user is logged in
        const authToken = user ? await user.getIdToken() : undefined;
        
        // Try to fetch the event with authentication if available
        if (authToken) {
          try {
            const fetchedEventData = await EventService.getEvent(eventId, authToken);
            setEvent(fetchedEventData);
            return;
          } catch (err) {
            console.warn('Failed to fetch event with auth, trying without:', err);
          }
        }

        // If no auth or auth failed, we can't fetch the specific event
        // For anonymous users, we'll show a message that they need to log in to view saved events
        setError('Please log in to view saved event details. You can continue as a guest to create new events.');
        
      } catch (err) {
        console.error('Error fetching event:', err);
        setError(err instanceof Error ? err.message : 'Failed to load event');
      } finally {
        setLoading(false);
      }
    };

    fetchEvent();
  }, [eventId, eventData, user]);

  // Populate registered vendors when event loads
  useEffect(() => {
    if (event && event.vendors) {
      setRegisteredVendors(event.vendors);
    } else {
      setRegisteredVendors([]);
    }
  }, [event]);

  // Fetch checklist (timeline) for this event when authenticated
  // Always refetch to ensure we have the latest data from Firebase
  useEffect(() => {
    const fetchChecklist = async () => {
      if (!user || !event) return;
      
      try {
        const authToken = await user.getIdToken();
        console.log(`Fetching checklist for event ${event.event_id}`);
        const cl = await EventService.getChecklistForEvent(event.event_id, authToken);
        console.log('Checklist fetched from Firebase:', cl);
        setChecklist(cl);
        
        // If currently editing, initialize timeline editor
        if (isEditing && cl?.timeline) {
          setEditedTimeline(cl.timeline.map((t: any) => ({ ...t })));
        }
      } catch (err) {
        console.warn('No checklist/timeline found for event or failed to fetch.', err);
        // If no checklist exists in Firebase yet, keep the initial checklist from props
        if (initialChecklist && !checklist) {
          setChecklist(initialChecklist);
        }
      }
    };
    fetchChecklist();
  }, [user, event?.event_id, isEditing]); // Removed 'checklist' from dependencies, added event.event_id to force refetch on event change

  // Fetch separate schedule doc (preferred source for editing)
  useEffect(() => {
    const fetchSchedule = async () => {
      if (!user || !event) return;
      try {
        const authToken = await user.getIdToken();
        const sched = await EventService.getScheduleForEvent(event.event_id, authToken);
        setScheduleDoc(sched);
        if (isEditing) {
          setEditedTimeline(sched.items.map(i => ({ ...i })));
        }
      } catch (e) {
        console.debug('No separate schedule yet (will be created on first save).');
      }
    };
    fetchSchedule();
  }, [user, event, isEditing]);

  // Check backend Firebase availability to enable/disable saving
  useEffect(() => {
    const checkFirebase = async () => {
      try {
        const res = await fetch('http://localhost:8000/');
        const data = await res.json();
        setFirebaseAvailable(Boolean(data.firebase_initialized));
      } catch (e) {
        setFirebaseAvailable(false);
      }
    };
    checkFirebase();
  }, []);

  // Mock data for when event is not loaded or for fallback
  const mockEvent = {
    id: eventId || '1',
    title: 'Annual Corporate Networking Summit',
    date: 'March 15, 2024',
    time: '9:00 AM - 5:00 PM',
    location: 'Grand Ballroom, Downtown Convention Center',
    description: 'Join us for our annual corporate networking summit featuring keynote speakers, panel discussions, and networking opportunities.',
    attendees: 150,
    maxCapacity: 200,
    status: 'confirmed',
    budget: {
      total: 25000,
      spent: 18500,
      remaining: 6500
    },
    organizer: 'Sarah Johnson',
    contact: 'sarah.johnson@company.com'
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="flex items-center gap-2">
          <Loader2 size={24} className="animate-spin" />
          <span>Loading event details...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-8">
        <div className="flex items-center gap-4 mb-6">
          <Button 
            variant="ghost" 
            size="icon"
            onClick={() => onNavigate('home')}
            className="hover:bg-gray-100"
          >
            <ArrowLeft size={20} />
          </Button>
          <div className="flex-1">
            <h1>Event Not Found</h1>
          </div>
        </div>
        <Card className="p-6 border-2 border-red-200 bg-red-50">
          <div className="flex items-center gap-2 mb-4">
            <AlertCircle size={20} className="text-red-600" />
            <h2 className="text-red-800">Error Loading Event</h2>
          </div>
          <p className="text-red-600 mb-4">{error}</p>
          <div className="flex gap-2">
            <Button 
              onClick={() => onNavigate('event-ai')}
              className="bg-gray-800 hover:bg-gray-700 text-white"
            >
              Create New Event
            </Button>
            <Button 
              onClick={() => onNavigate('login')}
              variant="outline"
            >
              Sign In to View Saved Events
            </Button>
          </div>
        </Card>
      </div>
    );
  }

  // Use real event data if available, otherwise fall back to mock data
  const displayEvent = event ? {
    id: event.event_id,
    title: event.name,
    date: new Date(event.start_time.value).toLocaleDateString(),
    time: event.all_day ? 'All Day' : new Date(event.start_time.value).toLocaleTimeString(),
    location: event.location.raw,
    description: event.description,
    attendees: event.attendees,
    maxCapacity: event.attendees + 50, // Estimate max capacity
    status: 'confirmed',
    budget: {
      total: 25000,
      spent: 18500,
      remaining: 6500
    },
    organizer: user?.displayName || 'Event Organizer',
    contact: user?.email || 'organizer@example.com'
  } : mockEvent;

  // For newly created events, show empty states
  const isNewEvent = event && event.event_creation_time && 
    (new Date().getTime() - new Date(event.event_creation_time).getTime()) < 60000; // Created within last minute

  // Use real checklist data if available, otherwise fall back to mock data
  let tasks;
  
  // PRIORITY: Always use checklist data if available, regardless of isNewEvent
  if (checklist && checklist.items && checklist.items.length > 0) {
    tasks = checklist.items.map(item => ({
      id: item.id,
      title: item.title,
      status: item.status,
      due_date: item.due_date ? new Date(item.due_date).toLocaleDateString('en-US', { month: '2-digit', day: '2-digit' }) : null,
      assignee: item.assignee || 'TBD',
      priority: item.priority,
      category: item.category
    }));
  } else if (isNewEvent) {
    tasks = [];
  } else {
    tasks = [
      { id: '1', title: 'Book venue', status: 'completed', due_date: '02/15', assignee: 'John D.', priority: 'high', category: 'venue' },
      { id: '2', title: 'Send invitations', status: 'completed', due_date: '02/20', assignee: 'Sarah J.', priority: 'high', category: 'marketing' },
      { id: '3', title: 'Confirm catering', status: 'in-progress', due_date: '03/01', assignee: 'Mike R.', priority: 'high', category: 'catering' },
      { id: '4', title: 'Setup registration desk', status: 'pending', due_date: '03/14', assignee: 'Lisa M.', priority: 'medium', category: 'logistics' },
      { id: '5', title: 'Test AV equipment', status: 'pending', due_date: '03/14', assignee: 'Tech Team', priority: 'medium', category: 'technology' },
      { id: '6', title: 'Prepare welcome bags', status: 'pending', due_date: '03/15', assignee: 'Volunteers', priority: 'low', category: 'logistics' }
    ];
  }


  const schedule = isNewEvent ? [] : [
    { time: '9:00 AM', title: 'Registration & Welcome Coffee', duration: '30 min' },
    { time: '9:30 AM', title: 'Opening Keynote', duration: '45 min' },
    { time: '10:15 AM', title: 'Networking Break', duration: '15 min' },
    { time: '10:30 AM', title: 'Panel Discussion', duration: '60 min' },
    { time: '11:30 AM', title: 'Workshop Sessions', duration: '90 min' }
  ];

  // Registered vendors now come from state (removed mock data)
  const mockVendorsDeprecated = isNewEvent ? [] : [
    {
      id: '1',
      name: 'Grand Vista Venues (deprecated)',
      category: 'Venue',
      rating: 4.8,
      status: 'confirmed',
      cost: '$8,500',
      contact: 'venues@grandvista.com'
    },
    {
      id: '2',
      name: 'Gourmet Catering Co.',
      category: 'Catering',
      rating: 4.9,
      status: 'confirmed',
      cost: '$6,200',
      contact: 'orders@gourmetcatering.com'
    },
    {
      id: '3',
      name: 'Harmony Sound Systems',
      category: 'Audio/Visual',
      rating: 4.7,
      status: 'pending',
      cost: '$1,800',
      contact: 'bookings@harmonysound.com'
    },
    {
      id: '4',
      name: 'Elite Photography Studio',
      category: 'Photography',
      rating: 4.9,
      status: 'confirmed',
      cost: '$2,000',
      contact: 'studio@elitephoto.com'
    }
  ];

  const getTaskIcon = (status: string) => {
    switch (status) {
      case 'completed': return <CheckCircle size={16} className="text-green-600" />;
      case 'in-progress': return <AlertCircle size={16} className="text-yellow-600" />;
      default: return <Circle size={16} className="text-gray-400" />;
    }
  };

  const getTaskStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800 border-green-300';
      case 'in-progress': return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      default: return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  const getVendorStatusColor = (status: string) => {
    switch (status) {
      case 'confirmed': return 'bg-green-100 text-green-800 border-green-300';
      case 'pending': return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      case 'declined': return 'bg-red-100 text-red-800 border-red-300';
      default: return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  // Determine which task list to show/edit when not in edit mode
  // Use checklist.items directly when available (they have the correct structure with status field)
  // Otherwise fall back to localTasks or transformed tasks
  const displayTasks = checklist && checklist.items ? (checklist.items || []) : (localTasks ?? tasks);
  const completedTasks = displayTasks.filter((t: any) => t.status === 'completed').length;
  const progressPercentage = displayTasks.length > 0 ? (completedTasks / displayTasks.length) * 100 : 0;

  // Edit mode handlers
  const isoToDateInput = (iso: string) => {
    try { return new Date(iso).toISOString().slice(0,10); } catch { return ''; }
  };
  const isoToTimeInput = (iso: string) => {
    try { return new Date(iso).toISOString().slice(11,16); } catch { return ''; }
  };
  const mergeDateTimeToISO = (dateStr: string, timeStr: string) => {
    try { return new Date(`${dateStr}T${timeStr}:00.000Z`).toISOString(); } catch { return new Date().toISOString(); }
  };

  const handleEditClick = () => {
    setIsEditing(true);
    // Initialize edited event with current event data
    setEditedEvent({
      name: event?.name || displayEvent.title,
      description: event?.description || displayEvent.description,
      location: event?.location || { raw: displayEvent.location, normalized: {} },
      start_time: event?.start_time || { value: new Date().toISOString(), timezone: 'UTC' },
      attendees: event?.attendees || displayEvent.attendees,
      all_day: event?.all_day || false,
      duration_minutes: event?.duration_minutes || 60,
      status: displayEvent.status
    });
    
    // Initialize edited checklist
    if (checklist) {
      setEditedChecklist({
        items: [...checklist.items]
      });
      // Initialize editable timeline from checklist.timeline if present
      if (checklist.timeline && Array.isArray(checklist.timeline)) {
        // Deep clone to avoid mutating original
        setEditedTimeline(checklist.timeline.map((t: any) => ({ ...t })));
      } else {
        setEditedTimeline([]);
      }
    } else {
      setEditedTimeline([]);
    }
  };

  const handleCancelClick = () => {
    setIsEditing(false);
    setEditedEvent(null);
    setEditedChecklist(null);
    setEditedTimeline(null);
  };

  const handleSaveClick = async () => {
    if (!user || !event) {
      toast.error('You must be logged in to save changes');
      return;
    }
    if (firebaseAvailable === false) {
      toast.error('Saving is disabled because Firebase is not configured. See FIREBASE_SETUP.md.');
      return;
    }

    console.log('=== SAVE DEBUG ===');
    console.log('Current event object:', event);
    console.log('Event ID being used:', event.event_id);
    console.log('User ID:', user.uid);
    console.log('Edited event:', editedEvent);

    setIsSaving(true);
    try {
      const authToken = await user.getIdToken();
      
      // Prepare update data for event
      const eventUpdates: any = {};
      if (editedEvent) {
        if (editedEvent.name !== event.name) eventUpdates.name = editedEvent.name;
        if (editedEvent.description !== event.description) eventUpdates.description = editedEvent.description;
        if (editedEvent.location?.raw !== event.location?.raw) eventUpdates.location = editedEvent.location;
        if (editedEvent.start_time?.value !== event.start_time?.value) eventUpdates.start_time = editedEvent.start_time;
        if (editedEvent.attendees !== event.attendees) eventUpdates.attendees = editedEvent.attendees;
        if (editedEvent.status !== displayEvent.status) eventUpdates.status = editedEvent.status;
      }

      // Save event updates if any changes
      if (Object.keys(eventUpdates).length > 0) {
        await EventService.updateEvent(event.event_id, eventUpdates, authToken);
      }

      // Persist schedule independently (preferred)
      if (editedTimeline && editedTimeline.length > 0) {
        await EventService.updateSchedule(event.event_id, editedTimeline, authToken);
      }

      // Keep checklist timeline in sync if exists
      if (checklist && editedTimeline) {
        await EventService.updateChecklist(checklist.checklist_id, { timeline: editedTimeline }, authToken);
      }

      // Update local state with saved data
      if (Object.keys(eventUpdates).length > 0) {
        setEvent({ ...event, ...eventUpdates });
      }
      if (scheduleDoc && editedTimeline) {
        setScheduleDoc({
          ...scheduleDoc,
          items: editedTimeline,
          updated_at: new Date().toISOString()
        });
      } else if (!scheduleDoc && editedTimeline) {
        // schedule just created on backend
        setScheduleDoc({
          schedule_id: 'new',
            event_id: event.event_id,
            user_id: user.uid,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
            items: editedTimeline
        });
      }
      if (checklist && editedTimeline) {
        setChecklist({
          ...checklist,
          timeline: editedTimeline,
          updated_at: new Date().toISOString()
        });
      }

      setIsEditing(false);
      setEditedEvent(null);
      setEditedChecklist(null);
  setEditedTimeline(null);
      toast.success('Changes saved successfully');
    } catch (err) {
        console.error('Error saving changes:', err);
        console.error('Full error object:', JSON.stringify(err, null, 2));
        const msg = (err as any)?.message || '';
        if (msg.includes('Firebase authentication service is not available')) {
          toast.error('Failed to save: Firebase is not configured on the backend (503). See FIREBASE_SETUP.md.');
        } else if (msg.includes('401') || msg.toLowerCase().includes('auth')) {
          toast.error('Failed to save: Please sign in and try again');
        } else {
          toast.error(`Failed to save changes: ${msg || 'Unknown error'}`);
        }
    } finally {
      setIsSaving(false);
    }
  };

  // Pressing Enter in single-line inputs should save changes
  const handleEnterToSave = (e: React.KeyboardEvent<HTMLInputElement | HTMLSelectElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      if (!isSaving) {
        handleSaveClick();
      }
    }
  };

  const updateEditedField = (field: string, value: any) => {
    setEditedEvent((prev: any) => ({ ...prev, [field]: value }));
  };

  // AI Vendor Suggestion Handlers
  const handleAISuggestClick = async () => {
    if (!user || !eventId) {
      toast.error('Please sign in to get AI vendor suggestions');
      return;
    }

    setShowSuggestionMode('ai-loading');
    setSuggestionsLoading(true);

    try {
      const authToken = await user.getIdToken();
      const suggestions = await EventService.getSuggestedVendors(eventId, authToken);
      
      // Filter out already-saved vendors
      const savedVendorIds = registeredVendors.map(v => v.vendor_id);
      const filteredSuggestions = suggestions.suggestions.filter(
        suggestion => !savedVendorIds.includes(suggestion.vendor_id)
      );
      
      setAiSuggestions({
        ...suggestions,
        suggestions: filteredSuggestions
      });
      setShowSuggestionMode('ai-results');
      toast.success(`Found ${filteredSuggestions.length} vendor suggestions!`);
    } catch (err) {
      console.error('Error getting vendor suggestions:', err);
      const msg = (err as any)?.message || '';
      toast.error(`Failed to get suggestions: ${msg}`);
      setShowSuggestionMode('choice'); // Reset to choice on error
    } finally {
      setSuggestionsLoading(false);
    }
  };

  const handleSaveVendor = async (
    vendorId: string,
    metadata: {
      added_via: string;
      suggestion_score: number;
      suggestion_id: string;
      estimated_cost_range: string;
    }
  ) => {
    if (!user || !eventId) {
      toast.error('Please sign in to save vendors');
      return;
    }

    try {
      const authToken = await user.getIdToken();
      
      const response = await EventService.saveVendorToEvent(
        eventId,
        vendorId,
        metadata,
        authToken
      );
      
      toast.success(`${response.vendor.vendor_name || 'Vendor'} saved to your event!`);
      
      // Add to registeredVendors local state
      setRegisteredVendors(prev => [...prev, response.vendor]);
      
      // FIX: Also update event.vendors to keep source of truth in sync
      setEvent(prevEvent => ({
        ...prevEvent,
        vendors: [...(prevEvent.vendors || []), response.vendor]
      }));
      
      // Note: The card itself will handle the fade-out after 2 seconds
      // We don't remove it immediately to show the success state
    } catch (err) {
      console.error('Error saving vendor:', err);
      const msg = (err as any)?.message || '';
      toast.error(`Failed to save vendor: ${msg}`);
      throw err;  // Re-throw for component to handle
    }
  };

  const handleRemoveVendor = async (vendorId: string) => {
    if (!user || !eventId) {
      toast.error('Please sign in to remove vendors');
      return;
    }

    try {
      const authToken = await user.getIdToken();
      await EventService.removeVendorFromEvent(eventId, vendorId, authToken);
      
      // Update registeredVendors local state
      setRegisteredVendors(prev => 
        prev.filter(v => v.vendor_id !== vendorId)
      );
      
      // FIX: Also update event.vendors to keep source of truth in sync
      setEvent(prevEvent => ({
        ...prevEvent,
        vendors: (prevEvent.vendors || []).filter(v => v.vendor_id !== vendorId)
      }));
      
      toast.success('Vendor removed from event');
    } catch (err) {
      console.error('Error removing vendor:', err);
      toast.error('Failed to remove vendor');
    }
  };

  const handleUpdateVendorNote = async (vendorId: string, notes: string) => {
    if (!user || !eventId) {
      toast.error('Please sign in to update vendor notes');
      return;
    }

    try {
      const authToken = await user.getIdToken();
      const response = await EventService.updateVendorNote(eventId, vendorId, notes, authToken);
      
      // Update registeredVendors local state
      setRegisteredVendors(prev => 
        prev.map(v => 
          v.vendor_id === vendorId 
            ? { ...v, notes: notes }
            : v
        )
      );
      
      // FIX: Also update event.vendors to keep source of truth in sync
      setEvent(prevEvent => ({
        ...prevEvent,
        vendors: (prevEvent.vendors || []).map(v => 
          v.vendor_id === vendorId 
            ? { ...v, notes: notes }
            : v
        )
      }));
      
      toast.success('Note saved successfully');
    } catch (err) {
      console.error('Error updating vendor note:', err);
      toast.error('Failed to save note');
      throw err; // Re-throw so the component can handle the error
    }
  };

  const handleSkipVendor = () => {
    // Skip is handled locally by the card component
    // No backend call needed
  };

  const handleUndoVendor = async (vendorId: string) => {
    if (!user || !eventId) return;
    
    try {
      const authToken = await user.getIdToken();
      await EventService.removeVendorFromEvent(eventId, vendorId, authToken);
      toast.info('Vendor removed from event');
      
      // Could optionally re-add to suggestions list here
      
    } catch (err) {
      console.error('Error undoing vendor save:', err);
      toast.error('Failed to undo');
    }
  };

  const handleRejectVendor = (vendorId: string) => {
    // Just remove from the suggestions list (no backend call needed)
    if (aiSuggestions) {
      setAiSuggestions({
        ...aiSuggestions,
        suggestions: aiSuggestions.suggestions.filter(s => s.vendor_id !== vendorId)
      });
    }
  };

  // Toggle task completion in the Event Progress list (quick checklist)
  const toggleTaskCompletion = async (taskId: string, checked: boolean) => {
    const newStatus = checked ? 'completed' : 'pending';
    
    // If we have a persisted checklist and can auth, optimistically update and persist
    if (checklist && user && firebaseAvailable !== false) {
      // Validate checklist_id exists
      if (!checklist.checklist_id) {
        console.error('Cannot update: checklist_id is missing');
        toast.error('Cannot save task status: checklist ID is missing.');
        return;
      }

      // Find the item to update and store its old status for rollback
      const itemToUpdate = (checklist.items || []).find((item: any) => item.id === taskId);
      if (!itemToUpdate) {
        console.error(`Cannot update: task with id ${taskId} not found in checklist`);
        toast.error('Task not found in checklist.');
        return;
      }

      const oldStatus = itemToUpdate.status;
      console.log(`Updating task ${taskId} from ${oldStatus} to ${newStatus}`);

      // Create updated items array for optimistic UI update
      const updatedItems = (checklist.items || []).map((item: any) =>
        item.id === taskId ? { ...item, status: newStatus } : item
      );

      // Optimistic UI update
      setChecklist({
        ...checklist,
        items: updatedItems,
        updated_at: new Date().toISOString(),
      } as any);

      try {
        const token = await user.getIdToken();
        console.log(`Calling EventService.updateChecklistItemStatus with checklist_id: ${checklist.checklist_id}, item_id: ${taskId}, status: ${newStatus}`);
        
        // Use the new granular endpoint that only updates the specific item's status
        const response = await EventService.updateChecklistItemStatus(
          checklist.checklist_id,
          taskId,
          newStatus as 'pending' | 'in-progress' | 'completed',
          token
        );
        
        console.log('Checklist item status update successful:', response);
        toast.success(checked ? 'Task marked as completed' : 'Task marked as pending');
      } catch (err) {
        console.error('Failed to persist checklist item status update:', err);
        console.error('Error details:', err instanceof Error ? err.message : JSON.stringify(err, null, 2));
        
        // Rollback to previous status
        const revertedItems = (checklist.items || []).map((item: any) =>
          item.id === taskId ? { ...item, status: oldStatus } : item
        );
        setChecklist({ 
          ...checklist, 
          items: revertedItems,
          updated_at: new Date().toISOString(),
        } as any);
        
        const errorMessage = err instanceof Error ? err.message : 'Unknown error';
        toast.error(`Could not save task status: ${errorMessage}. Please ensure you're signed in and the backend is running.`);
      }
      return;
    }

    // Fallback: maintain local-only task state if no checklist or auth/backend unavailable
    console.log('Using local-only task state (no checklist or auth unavailable)');
    setLocalTasks((prev) => {
      const base = prev ?? tasks;
      return base.map((t: any) => (t.id === taskId ? { ...t, status: newStatus } : t));
    });
    toast.success(checked ? 'Task marked as completed' : 'Task marked as pending');
  };

  // Mark all tasks as completed
  const completeAllTasks = async () => {
    // Update edited checklist immediately if in edit mode
    if (isEditing && editedChecklist) {
      setEditedChecklist((prev: any) => {
        const items = (prev?.items || []).map((i: any) => ({ ...i, status: 'completed' }));
        return { ...prev, items };
      });
    }

    if (checklist && user && firebaseAvailable !== false) {
      const updatedItems = (checklist.items || []).map((item: any) => ({ ...item, status: 'completed' }));
      // Optimistic UI update
      setChecklist({
        ...checklist,
        items: updatedItems,
        updated_at: new Date().toISOString(),
      } as any);
      try {
        const token = await user.getIdToken();
        await EventService.updateChecklist(checklist.checklist_id, { items: updatedItems }, token);
        toast.success('All tasks completed');
      } catch (err) {
        console.error('Failed to persist complete-all:', err);
        toast.error('Could not complete all tasks. Please try again.');
      }
      return;
    }

    // Local-only fallback
    setLocalTasks((prev) => {
      const base = prev ?? tasks;
      return base.map((t: any) => ({ ...t, status: 'completed' }));
    });
    toast.success('All tasks completed');
  };

  const handleDateChange = (dateStr: string) => {
    setEditedEvent((prev: any) => {
      const prevISO = prev?.start_time?.value || event?.start_time?.value || new Date().toISOString();
      const timeStr = isoToTimeInput(prevISO) || '09:00';
      const merged = mergeDateTimeToISO(dateStr, timeStr);
      return { ...prev, start_time: { ...(prev?.start_time || {}), value: merged, timezone: prev?.start_time?.timezone || event?.start_time?.timezone || 'UTC' } };
    });
  };

  const handleTimeChange = (timeStr: string) => {
    setEditedEvent((prev: any) => {
      const prevISO = prev?.start_time?.value || event?.start_time?.value || new Date().toISOString();
      const dateStr = isoToDateInput(prevISO) || isoToDateInput(new Date().toISOString());
      const merged = mergeDateTimeToISO(dateStr, timeStr);
      return { ...prev, start_time: { ...(prev?.start_time || {}), value: merged, timezone: prev?.start_time?.timezone || event?.start_time?.timezone || 'UTC' } };
    });
  };

  const updateChecklistItem = (itemId: string, field: string, value: any) => {
    setEditedChecklist((prev: any) => {
      const items = prev?.items || [];
      const updatedItems = items.map((item: any) => 
        item.id === itemId ? { ...item, [field]: value } : item
      );
      return { ...prev, items: updatedItems };
    });
  };

  // Helpers for schedule (timeline) editing
  const isoToTimeLabel = (iso: string) => {
    try {
      const d = new Date(iso);
      return d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    } catch { return ''; }
  };
  const isoToTimeInputForTimeline = (iso: string) => {
    try { return new Date(iso).toISOString().slice(11,16); } catch { return ''; }
  };
  const mergeEventDateWithTime = (timeStr: string) => {
    // merge provided HH:MM with the event date
    const baseISO = event?.start_time?.value || new Date().toISOString();
    const dateStr = isoToDateInput(baseISO) || isoToDateInput(new Date().toISOString());
    try { return new Date(`${dateStr}T${timeStr}:00.000Z`).toISOString(); } catch { return new Date().toISOString(); }
  };
  const updateTimelineItem = (itemId: string, field: 'title'|'start_time'|'duration_minutes', value: any) => {
    setEditedTimeline((prev) => {
      const list = Array.isArray(prev) ? prev.slice() : [];
      return list.map((it: any) => {
        if (it.id !== itemId) return it;
        if (field === 'start_time') {
          return { ...it, start_time: mergeEventDateWithTime(value) };
        }
        return { ...it, [field]: value };
      });
    });
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <section>
        <div className="flex items-center gap-4 mb-6">
          <Button 
            variant="ghost" 
            size="icon"
            onClick={() => onNavigate('home')}
            className="hover:bg-gray-100"
          >
            <ArrowLeft size={20} />
          </Button>
          <div className="flex-1">
            {isEditing ? (
              <Input
                value={editedEvent?.name ?? displayEvent.title}
                onChange={(e) => updateEditedField('name', (e as any).target.value)}
                onKeyDown={handleEnterToSave}
                className="border-2 border-gray-300 focus:border-gray-800 text-xl font-semibold"
                placeholder="Event title"
              />
            ) : (
              <h1>{displayEvent.title}</h1>
            )}
            <div className="flex items-center gap-4 text-gray-600 mt-2">
              <div className="flex items-center gap-1">
                <Calendar size={16} />
                {isEditing ? (
                  <Input
                    type="date"
                    value={isoToDateInput(editedEvent?.start_time?.value || event?.start_time?.value || new Date().toISOString())}
                    onChange={(e) => handleDateChange((e as any).target.value)}
                    onKeyDown={handleEnterToSave}
                    className="border-2 border-gray-300 focus:border-gray-800 h-8"
                  />
                ) : (
                  <span>{displayEvent.date}</span>
                )}
              </div>
              <div className="flex items-center gap-1">
                <Clock size={16} />
                {isEditing ? (
                  <Input
                    type="time"
                    value={isoToTimeInput(editedEvent?.start_time?.value || event?.start_time?.value || new Date().toISOString())}
                    onChange={(e) => handleTimeChange((e as any).target.value)}
                    onKeyDown={handleEnterToSave}
                    className="border-2 border-gray-300 focus:border-gray-800 h-8"
                  />
                ) : (
                  <span>{displayEvent.time}</span>
                )}
              </div>
              <div className="flex items-center gap-1">
                <MapPin size={16} />
                {isEditing ? (
                  <Input
                    value={editedEvent?.location?.raw ?? displayEvent.location}
                    onChange={(e) => updateEditedField('location', { raw: (e as any).target.value, normalized: {} })}
                    onKeyDown={handleEnterToSave}
                    className="border-2 border-gray-300 focus:border-gray-800 h-8"
                    placeholder="Location"
                  />
                ) : (
                  <span>{displayEvent.location}</span>
                )}
              </div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {!isEditing ? (
              <>
                <Button variant="outline" className="flex items-center gap-2">
                  <Share2 size={16} />
                  Share
                </Button>
                <Button variant="outline" className="flex items-center gap-2">
                  <Download size={16} />
                  Export
                </Button>
                <Button 
                  onClick={handleEditClick}
                  disabled={!user || !event}
                  className="bg-gray-800 hover:bg-gray-700 text-white flex items-center gap-2 disabled:opacity-50"
                >
                  <Edit size={16} />
                  Edit Event
                </Button>
              </>
            ) : (
              <>
                <Button 
                  variant="outline"
                  onClick={handleCancelClick}
                  disabled={isSaving}
                  className="flex items-center gap-2"
                >
                  Cancel
                </Button>
                <Button 
                  variant="outline"
                  onClick={handleSaveClick}
                  disabled={isSaving || firebaseAvailable === false}
                  className="flex items-center gap-2"
                >
                  {isSaving ? (
                    <>
                      <Loader2 size={16} className="animate-spin" />
                      Saving...
                    </>
                  ) : (
                    <>
                      <CheckCircle size={16} />
                      Save Changes
                    </>
                  )}
                </Button>
                {firebaseAvailable === false && (
                  <span className="text-xs text-red-600 ml-2">Firebase not configured. Saving disabled.</span>
                )}
              </>
            )}
          </div>
        </div>
      </section>

      {/* Event Overview */}
      <section className="grid grid-cols-3 gap-6">
        <div className="col-span-2 space-y-6">
          {/* Event Details */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <h2 className="mb-4">Event Details</h2>
            <div className="space-y-4">
              <div>
                <label className="text-sm text-gray-600 block mb-1">Event Title</label>
                {isEditing ? (
                  <Input
                    value={editedEvent?.name || ''}
                    onChange={(e) => updateEditedField('name', e.target.value)}
                    onKeyDown={handleEnterToSave}
                    className="border-2 border-gray-300 focus:border-gray-800"
                    placeholder="Event title"
                  />
                ) : (
                  <p className="font-medium">{displayEvent.title}</p>
                )}
              </div>
              <div>
                <label className="text-sm text-gray-600 block mb-1">Description</label>
                {isEditing ? (
                  <Textarea
                    value={editedEvent?.description || ''}
                    onChange={(e) => updateEditedField('description', e.target.value)}
                    className="border-2 border-gray-300 focus:border-gray-800 min-h-24"
                    placeholder="Event description"
                  />
                ) : (
                  <p>{displayEvent.description}</p>
                )}
              </div>
              <div>
                <label className="text-sm text-gray-600 block mb-1">Location</label>
                {isEditing ? (
                  <Input
                    value={editedEvent?.location?.raw || ''}
                    onChange={(e) => updateEditedField('location', { raw: e.target.value, normalized: {} })}
                    className="border-2 border-gray-300 focus:border-gray-800"
                    placeholder="Event location"
                  />
                ) : (
                  <p>{displayEvent.location}</p>
                )}
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm text-gray-600">Organizer</label>
                  <p>{displayEvent.organizer}</p>
                </div>
                <div>
                  <label className="text-sm text-gray-600">Contact</label>
                  <p>{displayEvent.contact}</p>
                </div>
              </div>
            </div>
          </Card>

          {/* Schedule */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <div className="flex items-center justify-between mb-4">
              <h2>Event Schedule</h2>
              <Button 
                variant="outline" 
                size="sm"
                onClick={() => onNavigate('schedule')}
              >
                View Full Schedule
              </Button>
            </div>
            <div className="space-y-3">
              {isEditing && (
                <div className="flex items-center justify-between mb-2">
                  <div className="text-sm text-gray-600">Edit the timeline: change time, title, and duration. Changes save with "Save Changes".</div>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      setEditedTimeline((prev) => {
                        const list = Array.isArray(prev) ? prev.slice() : [];
                        const newId = `timeline_${Date.now()}`;
                        const baseISO = event?.start_time?.value || new Date().toISOString();
                        list.push({
                          id: newId,
                          title: 'New schedule item',
                          start_time: baseISO,
                          duration_minutes: 30,
                          category: 'event',
                          location: event?.location?.raw || 'TBD',
                          responsible_party: 'TBD',
                          checklist_items: []
                        });
                        return list;
                      });
                    }}
                  >
                    + Add Item
                  </Button>
                </div>
              )}
              {/* Prefer schedule doc items; fallback to checklist timeline */}
              {((isEditing && editedTimeline) ? editedTimeline : (scheduleDoc?.items || checklist?.timeline || [])).length > 0 ? (
                ((isEditing && editedTimeline) ? editedTimeline! : (scheduleDoc?.items || checklist?.timeline || []) )
                  .slice()
                  .sort((a: any, b: any) => new Date(a.start_time).getTime() - new Date(b.start_time).getTime())
                  .map((item: any) => (
                  <div key={item.id} className="flex items-center gap-4 p-3 border border-gray-200 rounded-lg">
                    <div className="min-w-24">
                      {isEditing ? (
                        <Input
                          type="time"
                          value={isoToTimeInputForTimeline(item.start_time)}
                          onChange={(e: any) => updateTimelineItem(item.id, 'start_time', e.target.value)}
                          onKeyDown={handleEnterToSave}
                          className="h-8 text-sm"
                        />
                      ) : (
                        <div className="text-sm font-medium">{isoToTimeLabel(item.start_time)}</div>
                      )}
                    </div>
                    <div className="flex-1">
                      {isEditing ? (
                        <Input
                          value={item.title}
                          onChange={(e: any) => updateTimelineItem(item.id, 'title', e.target.value)}
                          onKeyDown={handleEnterToSave}
                          className="h-8 text-sm"
                          placeholder="Schedule item title"
                        />
                      ) : (
                        <div className="font-medium">{item.title}</div>
                      )}
                      <div className="text-sm text-gray-600">
                        {isEditing ? (
                          <div className="flex items-center gap-2">
                            <Input
                              type="number"
                              value={item.duration_minutes}
                              onChange={(e: any) => updateTimelineItem(item.id, 'duration_minutes', parseInt(e.target.value) || 0)}
                              onKeyDown={handleEnterToSave}
                              className="h-8 w-28 text-sm"
                              min={0}
                            />
                            <span>minutes</span>
                          </div>
                        ) : (
                          <span>{item.duration_minutes} min</span>
                        )}
                      </div>
                    </div>
                    {isEditing && (
                      <div className="flex items-center">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => {
                            setEditedTimeline((prev) => (Array.isArray(prev) ? prev.filter((it: any) => it.id !== item.id) : prev));
                          }}
                        >
                          Remove
                        </Button>
                      </div>
                    )}
                  </div>
                ))
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <Calendar size={32} className="mx-auto mb-2 text-gray-400" />
                  <p className="text-sm">No schedule items yet</p>
                  <p className="text-xs text-gray-400 mt-1">Generate a checklist to create a timeline, or add items later.</p>
                </div>
              )}
              {isEditing && !scheduleDoc && (
                <div className="text-xs text-amber-700 bg-amber-50 border border-amber-200 p-2 rounded">
                  A schedule document will be created automatically on save. Currently showing empty schedule.
                </div>
              )}
            </div>
          </Card>

          {/* Registered Vendors */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <div className="flex items-center justify-between mb-4">
              <h2>Registered Vendors</h2>
              <div className="flex items-center gap-3">
                <Button 
                  className="bg-gray-800 hover:bg-gray-700 text-white flex items-center gap-2"
                  onClick={handleAISuggestClick}
                  disabled={!user}
                >
                  <Sparkles size={16} />
                  Get AI Suggestions
                </Button>
                <Button 
                  className="bg-gray-800 hover:bg-gray-700 text-white flex items-center gap-2"
                  onClick={() => onNavigate('vendors')}
                >
                  <Plus size={16} />
                  Browse All Vendors
                </Button>
              </div>
            </div>

            {/* Show registered vendors if any exist */}
            {registeredVendors.length > 0 ? (
              <div className="mb-6">
                <div className="flex items-center gap-2 mb-3">
                  <CheckCircle className="text-green-600" size={20} />
                  <h3 className="font-semibold">Saved Vendors ({registeredVendors.length})</h3>
                </div>
                <div className="space-y-3">
                  {registeredVendors.map((vendor) => (
                    <RegisteredVendorCard
                      key={vendor.vendor_id}
                      vendor={vendor}
                      eventId={eventId}
                      onRemove={handleRemoveVendor}
                      onNoteUpdate={handleUpdateVendorNote}
                    />
                  ))}
                </div>
              </div>
            ) : (
              showSuggestionMode !== 'ai-loading' && showSuggestionMode !== 'ai-results' && (
                <div className="text-center py-8">
                  <Store size={48} className="mx-auto mb-4 text-gray-400" />
                  <p className="text-sm text-gray-600 mb-6">No vendors registered yet. Get AI suggestions or add them manually!</p>
                </div>
              )
            )}

            {/* Divider if both sections exist */}
            {registeredVendors.length > 0 && showSuggestionMode === 'ai-results' && (
              <div className="border-t-2 border-dashed border-gray-300 my-6"></div>
            )}

            {/* AI Suggestions section */}
            {showSuggestionMode === 'ai-results' && aiSuggestions && (
              <div className="space-y-4">
                <div className="bg-gradient-to-r from-purple-50 to-blue-50 border border-purple-200 rounded-lg p-4 mb-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Sparkles className="text-purple-600" size={20} />
                    <h3 className="font-semibold text-purple-900">AI-Suggested Vendors</h3>
                  </div>
                  <p className="text-sm text-purple-700">
                    {aiSuggestions.requirements_analyzed.reasoning || 'Based on your event context, we found these vendors'}
                  </p>
                </div>

                {aiSuggestions.suggestions.length > 0 ? (
                  <>
                    <div className="space-y-3">
                      {aiSuggestions.suggestions.map((vendor) => (
                        <VendorSuggestionCard
                          key={vendor.vendor_id}
                          vendor={vendor}
                          eventId={eventId || ''}
                          suggestionId={aiSuggestions.suggestion_id}
                          onSave={handleSaveVendor}
                          onSkip={() => handleRejectVendor(vendor.vendor_id)}
                          onUndo={handleUndoVendor}
                        />
                      ))}
                    </div>
                    
                    <div className="mt-4 pt-4 border-t border-gray-200 flex justify-center">
                      <Button 
                        variant="outline"
                        onClick={() => setShowSuggestionMode('choice')}
                        className="text-sm"
                      >
                        Start Over
                      </Button>
                    </div>
                  </>
                ) : (
                  <div className="text-center py-8 text-gray-500">
                    <p className="text-sm mb-4">No more suggestions available</p>
                    <Button 
                      variant="outline"
                      onClick={() => onNavigate('vendors')}
                      className="flex items-center gap-2 mx-auto"
                    >
                      <Plus size={16} />
                      Browse All Vendors
                    </Button>
                  </div>
                )}
              </div>
            )}

            {/* AI Loading State */}
            {showSuggestionMode === 'ai-loading' && (
              <div className="text-center py-12">
                <Loader2 className="animate-spin mx-auto mb-4 text-purple-600" size={48} />
                <h3 className="text-lg font-semibold mb-2">AI is analyzing your event...</h3>
                <p className="text-sm text-gray-600">Finding the best vendors for your needs</p>
              </div>
            )}

            {/* Choice state - only show if no vendors at all */}
            

            {/* Manual/Has Vendors State - DEPRECATED, keeping for backward compatibility */}
            {showSuggestionMode === 'manual' && registeredVendors.length > 0 && false && (
              <div className="space-y-3">
                {registeredVendors.map((vendor) => (
                  <div key={vendor.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <h4>{vendor.name}</h4>
                        <Badge className={`border ${getVendorStatusColor(vendor.status)}`}>
                          {vendor.status}
                        </Badge>
                      </div>
                      <div className="flex items-center gap-4 text-sm text-gray-600">
                        <span>{vendor.category}</span>
                        <div className="flex items-center gap-1">
                          <Star size={14} className="text-yellow-500 fill-current" />
                          <span>{vendor.rating}</span>
                        </div>
                        <span>{vendor.contact}</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-4">
                      <div className="text-right">
                        <div className="flex items-center gap-1 text-sm text-gray-600">
                          <DollarSign size={14} />
                          <span>{vendor.cost}</span>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button variant="outline" size="sm">Contact</Button>
                        <Button variant="ghost" size="sm">Details</Button>
                      </div>
                    </div>
                  </div>
                ))}
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-600">Total Vendor Costs:</span>
                    <span className="font-medium">$18,500</span>
                  </div>
                </div>
              </div>
            )}
          </Card>
        </div>

        <div className="space-y-6">
          {/* Progress Tracker */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <h3 className="mb-4">Event Progress</h3>
            <div className="space-y-4">
              {displayTasks.length > 0 ? (
                <>
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-gray-600">Tasks Completed</span>
                      <span>{completedTasks}/{displayTasks.length}</span>
                    </div>
                    <Progress value={progressPercentage} className="h-2" />
                  </div>
                  <div className="space-y-2 max-h-96 overflow-y-auto">
                    {(isEditing && editedChecklist ? editedChecklist.items : displayTasks).map((task: any) => (
                      <div key={task.id} className="flex items-center gap-2 text-sm">
                        {isEditing ? (
                          <>
                            <Input
                              value={task.title}
                              onChange={(e: any) => updateChecklistItem(task.id, 'title', e.target.value)}
                              onKeyDown={handleEnterToSave}
                              className="flex-1 h-7 text-sm border-gray-300"
                              placeholder="Task title"
                            />
                            <Input
                              value={task.assignee || ''}
                              onChange={(e: any) => updateChecklistItem(task.id, 'assignee', e.target.value)}
                              onKeyDown={handleEnterToSave}
                              className="w-28 h-7 text-sm border-gray-300"
                              placeholder="Assignee"
                            />
                          </>
                        ) : (
                          <>
                            <Checkbox
                              checked={task.status === 'completed'}
                              onCheckedChange={(val: boolean) => toggleTaskCompletion(task.id, Boolean(val))}
                              className="mr-1"
                              aria-label={`Mark ${task.title} as completed`}
                            />
                            <span className={`flex-1 line-clamp-1 ${task.status === 'completed' ? 'line-through text-gray-400' : ''}`}>{task.title}</span>
                            <Badge className={`text-xs border ${getTaskStatusColor(task.status)}`}>
                              {task.due_date || 'No due date'}
                            </Badge>
                          </>
                        )}
                      </div>
                    ))}
                  </div>
                  <div className="pt-2">
                    <Button
                      variant="outline"
                      size="sm"
                      className="w-full"
                      onClick={completeAllTasks}
                      disabled={displayTasks.length === 0 || completedTasks === displayTasks.length}
                    >
                      Complete All
                    </Button>
                  </div>
                </>
              ) : (
                <div className="text-center py-6 text-gray-500">
                  <CheckCircle size={32} className="mx-auto mb-2 text-gray-400" />
                  <p className="text-sm">No tasks created yet</p>
                  <p className="text-xs text-gray-400 mt-1">Start planning by adding tasks</p>
                </div>
              )}
            </div>
          </Card>

          {/* Event Stats */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <h3 className="mb-4">Event Stats</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Status</span>
                {isEditing ? (
                  <select
                    value={editedEvent?.status || displayEvent.status}
                    onChange={(e) => updateEditedField('status', e.target.value)}
                    className="border-2 border-gray-300 rounded px-2 py-1 text-sm focus:border-gray-800 focus:outline-none"
                  >
                    <option value="planning">Planning</option>
                    <option value="confirmed">Confirmed</option>
                    <option value="in-progress">In Progress</option>
                    <option value="completed">Completed</option>
                    <option value="cancelled">Cancelled</option>
                  </select>
                ) : (
                  <Badge className="bg-green-100 text-green-800 border-green-300">
                    {displayEvent.status}
                  </Badge>
                )}
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Attendees</span>
                {isEditing ? (
                  <Input
                    type="number"
                    value={editedEvent?.attendees || displayEvent.attendees}
                    onChange={(e) => updateEditedField('attendees', parseInt(e.target.value) || 0)}
                    onKeyDown={handleEnterToSave}
                    className="w-24 border-2 border-gray-300 focus:border-gray-800"
                    min="0"
                  />
                ) : (
                  <div className="flex items-center gap-1">
                    <Users size={16} />
                    <span>{displayEvent.attendees}/{displayEvent.maxCapacity}</span>
                  </div>
                )}
              </div>
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-gray-600">Capacity</span>
                  <span>{Math.round((displayEvent.attendees / displayEvent.maxCapacity) * 100)}%</span>
                </div>
                <Progress value={(displayEvent.attendees / displayEvent.maxCapacity) * 100} className="h-2" />
              </div>
            </div>
          </Card>

          {/* Budget Overview */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <h3 className="mb-4">Budget Overview</h3>
            <div className="space-y-4">
              {isNewEvent ? (
                <div className="text-center py-6 text-gray-500">
                  <DollarSign size={32} className="mx-auto mb-2 text-gray-400" />
                  <p className="text-sm">No budget set yet</p>
                  <p className="text-xs text-gray-400 mt-1">Set your budget to track expenses</p>
                </div>
              ) : (
                <>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-600">Total Budget</span>
                    <span>${displayEvent.budget.total.toLocaleString()}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-600">Spent</span>
                    <span>${displayEvent.budget.spent.toLocaleString()}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-600">Remaining</span>
                    <span className="text-green-600">${displayEvent.budget.remaining.toLocaleString()}</span>
                  </div>
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-gray-600">Budget Used</span>
                      <span>{Math.round((displayEvent.budget.spent / displayEvent.budget.total) * 100)}%</span>
                    </div>
                    <Progress value={(displayEvent.budget.spent / displayEvent.budget.total) * 100} className="h-2" />
                  </div>
                </>
              )}
            </div>
          </Card>
        </div>
      </section>
    </div>
  );
}