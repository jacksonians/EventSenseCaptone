import { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Input } from './ui/input';
import { Textarea } from './ui/textarea';
import { Wand2, Sparkles, MessageSquare, Calendar, MapPin, Users, Loader2, CheckCircle, Clock, Brain, ListChecks } from 'lucide-react';
import { EventService, EventExtractResponse, EventWithChecklistResponse, EventChecklist } from '../services/eventService';
import { toast } from 'react-hot-toast';
import { useAuth } from '../hooks/useAuth';


interface EventAIPageProps {
  onNavigate: (page: string, eventId?: string, eventData?: EventExtractResponse, checklist?: EventChecklist) => void;
  eventId?: string;
  eventData?: EventExtractResponse | null; // make both optional
}

export function EventAIPage({ onNavigate, eventId, eventData = null }: EventAIPageProps) {
  const [prompt, setPrompt] = useState('');
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [loadingStep, setLoadingStep] = useState<'idle' | 'extracting' | 'generating_checklist' | 'complete'>('idle');
  const [error, setError] = useState<string | null>(null);
  const [checklist, setChecklist] = useState<EventChecklist | null>(null);
  const { user } = useAuth();

  useEffect(() => {
    if (eventData) {
      console.log('Loaded event data for modification:', eventData);
    }
  }, [eventData]);

  const generateSuggestions = async () => {
    if (!prompt.trim()) {
      setError('Please enter an event description');
      return;
    }


    if (!user) {
      onNavigate('login');
      return;
    }

    setIsLoading(true);
    setLoadingStep('extracting');
    setError(null);
    setSuggestions([]);
    setChecklist(null);

    try {
      // Get auth token if user is logged in
      const authToken = user ? await user.getIdToken() : undefined;
      
      // Step 1: Extract event information
      setLoadingStep('extracting');

      // If we're modifying a template / existing event, prepend the existing
      // event details so the AI knows what to keep and what to change.
      let finalPrompt = prompt;
      if (eventData) {
        const startRaw = eventData.start_time?.value;
        let dateForPrompt = startRaw ?? '';
        let timeForPrompt = '';
        try {
          if (startRaw) {
            const d = new Date(startRaw);
            dateForPrompt = d.toLocaleDateString();
            timeForPrompt = d.toLocaleTimeString();
          }
        } catch (e) {
          // fall back to raw string
        }

        const existingDetails = [
          `Name: ${eventData.name ?? ''}`,
          `Date: ${dateForPrompt}`,
          `Time: ${timeForPrompt}`,
          `Location: ${eventData.location?.raw ?? ''}`,
          `Attendees: ${eventData.attendees ?? ''}`,
          `Description: ${eventData.description ?? ''}`
        ].join('\n');

        finalPrompt = `Use these existing event details to fulfill the user's request:\n${existingDetails}\n\nHere are the changes the user wants to make to this event template:\n${prompt}`;
      }

      // Call the backend API to extract event information and generate checklist
      const response: EventWithChecklistResponse = await EventService.extractEventWithChecklist(
        eventData,
        finalPrompt,
        authToken
      );

  const { event: extractedEvent, checklist: generatedChecklist } = response;

      // Step 2: Generate checklist (if not already done by backend)
      if (generatedChecklist) {
        setLoadingStep('generating_checklist');
        // Simulate a small delay to show the checklist generation step
        await new Promise(resolve => setTimeout(resolve, 1000));
      }

  // Step 3: Complete
      setLoadingStep('complete');
      // Brief pause to show completion state
      await new Promise(resolve => setTimeout(resolve, 300));

  // Toast success for event generation
  toast.success(`Successfully generated event${extractedEvent?.name ? `: ${extractedEvent.name}` : ''}`);

      // Generate suggestions based on the extracted event
      const eventSuggestions = [
        `Event "${extractedEvent.name}" scheduled for ${new Date(extractedEvent.start_time.value).toLocaleDateString()}`,
        `Location: ${extractedEvent.location.raw}`,
        `Expected attendees: ${extractedEvent.attendees} people`,
        `Duration: ${extractedEvent.duration_minutes} minutes`,
        `All day event: ${extractedEvent.all_day ? 'Yes' : 'No'}`,
        `Description: ${extractedEvent.description}`
      ];

      // Add checklist information if available
      if (generatedChecklist) {
        eventSuggestions.push(`✅ AI-generated checklist with ${generatedChecklist.total_tasks} tasks ready!`);
        setChecklist(generatedChecklist);
      } else if (response.requires_auth_for_checklist) {
        eventSuggestions.push(`🔐 Sign in to get AI-generated checklist and timeline`);
        toast('🔐 Sign in to get AI-generated checklist and timeline');
      } else {
        eventSuggestions.push(`⚠️ Checklist generation failed - please try again`);
        toast.error('Checklist generation failed – please try again');
      }
      
      setSuggestions(eventSuggestions);

      // Navigate to the single event page with the extracted event and checklist
      onNavigate('event', extractedEvent.event_id, extractedEvent, generatedChecklist || undefined);
      
    } catch (error) {
      console.error('Error extracting event:', error);
      setError(error instanceof Error ? error.message : 'Failed to extract event information');
      toast.error('Failed to generate event');
      
      // Fallback to mock suggestions if API fails
      const mockSuggestions = [
        "Consider a cocktail reception from 6-8 PM to encourage networking",
        "Book the Grand Ballroom for 150 guests with round table seating",
        "Hire a live jazz quartet for ambient background music",
        "Set up a photo booth with custom branded backdrop",
        "Arrange vegan and gluten-free menu options",
        "Create digital invitations with RSVP tracking"
      ];
      setSuggestions(mockSuggestions);
    } finally {
      setIsLoading(false);
      setLoadingStep('idle');
    }
  };

  const getLoadingMessage = () => {
    switch (loadingStep) {
      case 'extracting':
        return 'Analyzing your event description...';
      case 'generating_checklist':
        return 'Generating AI checklist and timeline...';
      case 'complete':
        return 'Processing complete!';
      default:
        return 'Processing...';
    }
  };

  const getLoadingIcon = () => {
    switch (loadingStep) {
      case 'extracting':
        return <Brain size={16} className="animate-pulse" />;
      case 'generating_checklist':
        return <ListChecks size={16} className="animate-pulse" />;
      case 'complete':
        return <CheckCircle size={16} className="text-green-600" />;
      default:
        return <Loader2 size={16} className="animate-spin" />;
    }
  };

  return (
    <div className="space-y-8">
      {/* AI Prompt Section */}
      <section>
        <div className="flex items-center gap-3 mb-6">
          <Wand2 size={24} className="text-gray-800" />
          <h1>Event AI Assistant</h1>
        </div>
        
        <Card className="p-6 border-2 border-gray-800 bg-white">
          <div className="space-y-4">
            <div>
              {eventData && (() => {
                const startRaw = eventData.start_time?.value;
                let dateDisplay = '';
                let timeDisplay = '';
                try {
                  if (startRaw) {
                    const d = new Date(startRaw);
                    dateDisplay = d.toLocaleDateString();
                    timeDisplay = d.toLocaleTimeString();
                  }
                } catch (e) {
                  dateDisplay = startRaw || '';
                  timeDisplay = '';
                }

                return (
                  <div className="mb-6 p-4 border-2 border-gray-200 rounded-lg bg-gray-50">
                    <h3 className="font-semibold mb-2 text-gray-800">Existing Event Details</h3>
                    <ul className="text-sm text-gray-700 space-y-1">
                      <li><strong>Name:</strong> {eventData.name}</li>
                      <li><strong>Date:</strong> {dateDisplay || '—'}</li>
                      <li><strong>Time:</strong> {timeDisplay || '—'}</li>
                      <li><strong>Location:</strong> {eventData.location?.raw}</li>
                      <li><strong>Attendees:</strong> {eventData.attendees}</li>
                      <li><strong>Description:</strong> {eventData.description}</li>
                    </ul>
                  </div>
                );
              })()}
              <label className="block mb-2">
                {eventData ? 'How do you want to modify this event?' : 'Describe your event idea'}
              </label>
              <Textarea
                placeholder={
                  eventData
                    ? 'Add or change something about this event (e.g., change location, add catering, etc.)'
                    : 'I want to plan a corporate networking event for 150 people in downtown...'
                }
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                className="min-h-24 border-2 border-gray-300 focus:border-gray-800"
              />
            </div>
            
            <Button 
              onClick={generateSuggestions}
              disabled={isLoading}
              className="bg-gray-800 hover:bg-gray-700 text-white flex items-center gap-2 disabled:opacity-50"
            >
              {isLoading ? (
                <>
                  {getLoadingIcon()}
                  {getLoadingMessage()}
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  Generate AI Suggestions
                </>
              )}
            </Button>
          </div>
        </Card>
        
        {/* Loading Progress Indicator */}
        {isLoading && (
          <Card className="mt-4 p-6 border-2 border-blue-200 bg-blue-50">
            <div className="space-y-4">
              <div className="flex items-center gap-3">
                <Clock size={20} className="text-blue-600" />
                <h3 className="text-lg font-semibold text-blue-800">AI Processing in Progress</h3>
              </div>
              
              <div className="space-y-3">
                {/* Step 1: Event Extraction */}
                <div className={`flex items-center gap-3 p-3 rounded-lg transition-all duration-300 ${
                  loadingStep === 'extracting' 
                    ? 'bg-blue-100 border-2 border-blue-300' 
                    : loadingStep === 'generating_checklist' || loadingStep === 'complete'
                    ? 'bg-green-100 border-2 border-green-300'
                    : 'bg-gray-100 border-2 border-gray-200'
                }`}>
                  <div className="flex-shrink-0">
                    {loadingStep === 'extracting' ? (
                      <Brain size={20} className="text-blue-600 animate-pulse" />
                    ) : loadingStep === 'generating_checklist' || loadingStep === 'complete' ? (
                      <CheckCircle size={20} className="text-green-600" />
                    ) : (
                      <Clock size={20} className="text-gray-400" />
                    )}
                  </div>
                  <div className="flex-1">
                    <p className={`font-medium ${
                      loadingStep === 'extracting' 
                        ? 'text-blue-800' 
                        : loadingStep === 'generating_checklist' || loadingStep === 'complete'
                        ? 'text-green-800'
                        : 'text-gray-600'
                    }`}>
                      Extracting Event Details
                    </p>
                    <p className="text-sm text-gray-600">
                      Analyzing your description to identify key event information
                    </p>
                  </div>
                  {loadingStep === 'extracting' && (
                    <Loader2 size={16} className="animate-spin text-blue-600" />
                  )}
                </div>

                {/* Step 2: Checklist Generation */}
                <div className={`flex items-center gap-3 p-3 rounded-lg transition-all duration-300 ${
                  loadingStep === 'generating_checklist' 
                    ? 'bg-blue-100 border-2 border-blue-300' 
                    : loadingStep === 'complete'
                    ? 'bg-green-100 border-2 border-green-300'
                    : 'bg-gray-100 border-2 border-gray-200'
                }`}>
                  <div className="flex-shrink-0">
                    {loadingStep === 'generating_checklist' ? (
                      <ListChecks size={20} className="text-blue-600 animate-pulse" />
                    ) : loadingStep === 'complete' ? (
                      <CheckCircle size={20} className="text-green-600" />
                    ) : (
                      <Clock size={20} className="text-gray-400" />
                    )}
                  </div>
                  <div className="flex-1">
                    <p className={`font-medium ${
                      loadingStep === 'generating_checklist' 
                        ? 'text-blue-800' 
                        : loadingStep === 'complete'
                        ? 'text-green-800'
                        : 'text-gray-600'
                    }`}>
                      Generating AI Checklist
                    </p>
                    <p className="text-sm text-gray-600">
                      Creating personalized tasks and timeline for your event
                    </p>
                  </div>
                  {loadingStep === 'generating_checklist' && (
                    <Loader2 size={16} className="animate-spin text-blue-600" />
                  )}
                </div>

                {/* Step 3: Complete */}
                {loadingStep === 'complete' && (
                  <div className="flex items-center gap-3 p-3 rounded-lg bg-green-100 border-2 border-green-300">
                    <div className="flex-shrink-0">
                      <CheckCircle size={20} className="text-green-600" />
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-green-800">
                        Processing Complete!
                      </p>
                      <p className="text-sm text-gray-600">
                        Your event details and checklist are ready
                      </p>
                    </div>
                  </div>
                )}
              </div>

              {/* Progress Bar */}
              <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
                <div 
                  className={`h-2 rounded-full transition-all duration-700 ease-out ${
                    loadingStep === 'extracting' 
                      ? 'bg-gradient-to-r from-blue-500 to-blue-600 w-1/3' 
                      : loadingStep === 'generating_checklist'
                      ? 'bg-gradient-to-r from-blue-500 to-blue-600 w-2/3'
                      : loadingStep === 'complete'
                      ? 'bg-gradient-to-r from-green-500 to-green-600 w-full'
                      : 'bg-gray-300 w-0'
                  }`}
                >
                  {loadingStep !== 'idle' && loadingStep !== 'complete' && (
                    <div className="h-full w-full bg-gradient-to-r from-transparent via-white to-transparent opacity-30 animate-pulse"></div>
                  )}
                </div>
              </div>
              
              {/* Estimated Time */}
              <div className="text-center">
                <p className="text-sm text-gray-600">
                  {loadingStep === 'extracting' && 'This usually takes 10-15 seconds...'}
                  {loadingStep === 'generating_checklist' && 'Almost done! Generating your checklist...'}
                  {loadingStep === 'complete' && '✨ Ready to go!'}
                </p>
              </div>
            </div>
          </Card>
        )}
        
        {/* Error Display */}
        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-600">{error}</p>
          </div>
        )}
      </section>

      {/* AI Suggestions */}
      {suggestions.length > 0 && (
        <section>
          <h2 className="mb-4">AI Recommendations</h2>
          <div className="grid gap-4">
            {suggestions.map((suggestion, index) => (
              <Card key={index} className="p-4 border-2 border-gray-800 bg-white hover:bg-gray-50 transition-colors">
                <div className="flex items-start gap-3">
                  <MessageSquare size={20} className="text-gray-600 mt-1 flex-shrink-0" />
                  <p className="text-gray-700">{suggestion}</p>
                </div>
              </Card>
            ))}
          </div>
        </section>
      )}

      {/* Quick Actions */}
      <section>
        <h2 className="mb-4">Quick Actions</h2>
        <div className="grid grid-cols-3 gap-4">
          <Card 
            className="p-6 border-2 border-gray-800 bg-white hover:bg-gray-50 transition-colors cursor-pointer"
            onClick={() => onNavigate('schedule')}
          >
            <Calendar size={32} className="text-gray-600 mb-3" />
            <h3>Schedule Planning</h3>
            <p className="text-gray-600">Create detailed event timeline</p>
          </Card>
          
          <Card 
            className="p-6 border-2 border-gray-800 bg-white hover:bg-gray-50 transition-colors cursor-pointer"
            onClick={() => onNavigate('vendors')}
          >
            <MapPin size={32} className="text-gray-600 mb-3" />
            <h3>Find Venues</h3>
            <p className="text-gray-600">Discover perfect event locations</p>
          </Card>
          
          <Card className="p-6 border-2 border-gray-800 bg-white hover:bg-gray-50 transition-colors cursor-pointer">
            <Users size={32} className="text-gray-600 mb-3" />
            <h3>Guest Management</h3>
            <p className="text-gray-600">Organize attendee lists and RSVPs</p>
          </Card>
        </div>
      </section>
    </div>
  );
}