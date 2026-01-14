import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Input } from './ui/input';
import { Textarea } from './ui/textarea';
import { ArrowLeft, Calendar, MapPin, Users, Clock, Edit, Share2, Download, CheckCircle, AlertCircle, Circle, Store, Plus, Star, DollarSign, Loader2, Save, X } from 'lucide-react';
import { EventService, EventExtractResponse, EventChecklist } from '../services/eventService';
import { useAuth } from '../hooks/useAuth';

interface TemplateEventPageProps {
  onNavigate: (page: string) => void;
  eventId?: string;
  eventData?: EventExtractResponse;
  checklist?: EventChecklist;
}

export function TemplateEventPage({ onNavigate, eventId, eventData, checklist: initialChecklist }: TemplateEventPageProps) {
  const [event, setEvent] = useState(null);
  const [checklist, setChecklist] = useState(initialChecklist || null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editedEvent, setEditedEvent] = useState(null);
  const [editedChecklist, setEditedChecklist] = useState(null);
  const [isSaving, setIsSaving] = useState(false);
  const [firebaseAvailable, setFirebaseAvailable] = useState<boolean | null>(null);
  const { user } = useAuth();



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

  const registeredVendors = isNewEvent ? [] : [
    {
      id: '1',
      name: 'Grand Vista Venues',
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

  const completedTasks = checklist ? checklist.completed_tasks : tasks.filter(t => t.status === 'completed').length;
  const progressPercentage = checklist ? checklist.progress_percentage : (tasks.length > 0 ? (completedTasks / tasks.length) * 100 : 0);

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
    }
  };

  const handleCancelClick = () => {
    setIsEditing(false);
    setEditedEvent(null);
    setEditedChecklist(null);
  };

  const handleSaveClick = async () => {
    if (!user || !event) {
      alert('You must be logged in to save changes');
      return;
    }
    if (firebaseAvailable === false) {
      alert('Saving is disabled because Firebase is not configured. See FIREBASE_SETUP.md.');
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

      // Save checklist updates if modified
      if (editedChecklist && checklist) {
        await EventService.updateChecklist(checklist.checklist_id, {
          items: editedChecklist.items
        }, authToken);
      }

      // Update local state with saved data
      if (Object.keys(eventUpdates).length > 0) {
        setEvent({ ...event, ...eventUpdates });
      }
      if (editedChecklist && checklist) {
        setChecklist({
          ...checklist,
          items: editedChecklist.items,
          updated_at: new Date().toISOString()
        });
      }

      setIsEditing(false);
      setEditedEvent(null);
      setEditedChecklist(null);
      alert('Changes saved successfully!');
    } catch (err) {
        console.error('Error saving changes:', err);
        console.error('Full error object:', JSON.stringify(err, null, 2));
        const msg = (err as any)?.message || '';
        if (msg.includes('Firebase authentication service is not available')) {
          alert('Failed to save: Firebase is not configured on the backend (503). Please add backend/config/firebase-service-account.json or set FIREBASE_SERVICE_ACCOUNT. See FIREBASE_SETUP.md.');
        } else if (msg.includes('401') || msg.toLowerCase().includes('auth')) {
          alert('Failed to save: You need to be signed in. Please log in and try again.');
        } else {
          alert(`Failed to save changes: ${msg || 'Unknown error'}. Check console for details.`);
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
            <Button 
                  onClick={() => {
                    console.log(eventData); 
                    if (!user) {
                      onNavigate('login');
                      return;
                    }
                    onNavigate('event-ai', eventId, eventData);}}
                  className="bg-dark-blue hover:bg-gray-700 text-white flex items-center gap-2 disabled:opacity-50"
                >
                  <Edit size={16} />
                  Event AI
                </Button>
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
              {schedule.length > 0 ? (
                schedule.map((item, index) => (
                  <div key={index} className="flex items-center gap-4 p-3 border border-gray-200 rounded-lg">
                    <div className="text-sm font-medium min-w-20">{item.time}</div>
                    <div className="flex-1">
                      <div className="font-medium">{item.title}</div>
                      <div className="text-sm text-gray-600">{item.duration}</div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <Calendar size={32} className="mx-auto mb-2 text-gray-400" />
                  <p className="text-sm">No schedule items yet</p>
                  <p className="text-xs text-gray-400 mt-1">Add events to create your timeline</p>
                </div>
              )}
            </div>
          </Card>

          {/* Registered Vendors */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <div className="flex items-center justify-between mb-4">
              <h2>Registered Vendors</h2>
              <Button 
                className="bg-gray-800 hover:bg-gray-700 text-white flex items-center gap-2"
                onClick={() => onNavigate('vendors')}
              >
                <Plus size={16} />
                Add New Vendors
              </Button>
            </div>
            <div className="space-y-3">
              {registeredVendors.length > 0 ? (
                <>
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
                </>
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <Store size={32} className="mx-auto mb-2 text-gray-400" />
                  <p className="text-sm">No vendors registered yet</p>
                  <p className="text-xs text-gray-400 mt-1">Browse the marketplace to find vendors</p>
                </div>
              )}
            </div>
          </Card>
        </div>

        <div className="space-y-6">
          {/* Progress Tracker */}
          <Card className="p-6 border-2 border-gray-800 bg-white">
            <h3 className="mb-4">Event Progress</h3>
            <div className="space-y-4">
              {tasks.length > 0 ? (
                <>
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-gray-600">Tasks Completed</span>
                      <span>{completedTasks}/{tasks.length}</span>
                    </div>
                    <Progress value={progressPercentage} className="h-2" />
                  </div>
                  <div className="space-y-2">
                    {(isEditing && editedChecklist ? editedChecklist.items : tasks).slice(0, 4).map((task: any) => (
                      <div key={task.id} className="flex items-center gap-2 text-sm">
                        {getTaskIcon(task.status)}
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
                            <span className="flex-1">{task.title}</span>
                            <Badge className={`text-xs border ${getTaskStatusColor(task.status)}`}>
                              {task.due_date || 'No due date'}
                            </Badge>
                          </>
                        )}
                      </div>
                    ))}
                  </div>
                  <Button variant="outline" size="sm" className="w-full">
                    View All Tasks
                  </Button>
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