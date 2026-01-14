// Event service for API calls
const API_BASE_URL = 'http://localhost:8000/v1';

export interface EventExtractRequest {
  text: string;
  time_now: string;
}

export interface TimeInfo {
  value: string;
  timezone: string;
}

export interface LocationNormalized {
  venue?: string;
  street?: string;
  locality?: string;
  region?: string;
  country?: string;
  latitude?: number;
  longitude?: number;
}

export interface Location {
  raw: string;
  normalized: LocationNormalized;
}

export interface EventExtractResponse {
  event_id: string;
  user_id: string;
  event_creation_time: string;
  name: string;
  description: string;
  start_time: TimeInfo;
  all_day: boolean;
  duration_minutes: number;
  vendor_ids: string[];
  location: Location;
  attendees: number;
}

// Checklist interfaces
export interface ChecklistItem {
  id: string;
  title: string;
  status: 'pending' | 'in-progress' | 'completed';
  priority: 'low' | 'medium' | 'high' | 'critical';
  due_date?: string;
  estimated_duration_hours?: number;
  category: string;
  assignee?: string;
  dependencies?: string[];
}

export interface TimelineEvent {
  id: string;
  title: string;
  start_time: string;
  duration_minutes: number;
  category: string;
  location?: string;
  responsible_party?: string;
  checklist_items?: string[];
}

export interface EventChecklist {
  checklist_id: string;
  event_id: string;
  user_id: string;
  created_at: string;
  updated_at: string;
  items: ChecklistItem[];
  timeline: TimelineEvent[];
  total_tasks: number;
  completed_tasks: number;
  progress_percentage: number;
}

export interface EventWithChecklistResponse {
  event: EventExtractResponse;
  checklist?: EventChecklist;
  event_saved: boolean;
  checklist_generated: boolean;
  requires_auth_for_checklist: boolean;
}

// Separate schedule document interface
export interface EventSchedule {
  schedule_id: string;
  event_id: string;
  user_id: string;
  created_at: string;
  updated_at: string;
  items: TimelineEvent[];
}

// Vendor Suggestion Interfaces
export interface VendorSuggestion {
  vendor_id: string;
  vendor_name: string;
  category: string;
  rating: number;
  relevance_score: number;
  match_reasons: string[];
  estimated_cost_range: string;
  location?: string;
  specialty?: string;
  availability?: string;
}

export interface VendorSuggestionsResponse {
  suggestion_id: string;
  event_id: string;
  suggestions: VendorSuggestion[];
  generated_at: string;
  requirements_analyzed: Record<string, any>;
}

export class EventService {
  private static async makeRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`;
    
    const defaultHeaders = {
      'Content-Type': 'application/json',
    };

    const config: RequestInit = {
      ...options,
      headers: {
        ...defaultHeaders,
        ...options.headers,
      },
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
          errorData.detail || 
          `HTTP error! status: ${response.status}`
        );
      }

      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  static async extractEvent(
    text: string,
    authToken?: string
  ): Promise<EventExtractResponse> {
    const requestData: EventExtractRequest = {
      text,
      time_now: new Date().toISOString(),
    };

    const headers: Record<string, string> = {};
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`;
    }

    return this.makeRequest<EventExtractResponse>('/events/extract', {
      method: 'POST',
      body: JSON.stringify(requestData),
      headers,
    });
  }

  static async getUserEvents(authToken: string): Promise<{ events: EventExtractResponse[]; count: number }> {
    return this.makeRequest<{ events: EventExtractResponse[]; count: number }>('/events', {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${authToken}`,
      },
    });
  }

  static async getVendors(authToken: string): Promise<{ }> {
    return this.makeRequest<{ }>('/vendors', {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${authToken}`,
      },
    });
  }

  static async getEvent(eventId: string, authToken: string): Promise<EventExtractResponse> {
    return this.makeRequest<EventExtractResponse>(`/events/${eventId}`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${authToken}`,
      },
    });
  }

  static async deleteEvent(eventId: string, authToken: string): Promise<{ message: string }> {
    return this.makeRequest<{ message: string }>(`/events/${eventId}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${authToken}`,
      },
    });
  }

  static async updateEvent(
    eventId: string, 
    updateData: Partial<EventExtractResponse>,
    authToken: string
  ): Promise<{ message: string; event_id: string; updated_fields: string[] }> {
    return this.makeRequest<{ message: string; event_id: string; updated_fields: string[] }>(
      `/events/${eventId}`,
      {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async updateChecklist(
    checklistId: string,
    updateData: { items?: ChecklistItem[]; timeline?: TimelineEvent[] },
    authToken: string
  ): Promise<{ message: string; checklist_id: string; updated_fields: string[] }> {
    return this.makeRequest<{ message: string; checklist_id: string; updated_fields: string[] }>(
      `/checklists/${checklistId}`,
      {
        method: 'PUT',
        body: JSON.stringify(updateData),
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }
  static async addVendorToEvent(
    eventId: string,
    vendorId: string,
    authToken: string
  ): Promise<{ message: string; event_id: string; vendor_id: string }> {
    return this.makeRequest<{ message: string; event_id: string; vendor_id: string }>(
      `/events/${eventId}/vendors`,
      {
        method: 'POST',
        body: JSON.stringify({ vendor_id: vendorId }),
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async removeVendorFromEvent(
    eventId: string,
    vendorId: string,
    authToken: string
  ): Promise<{ message: string; event_id: string; vendor_id: string }> {
    return this.makeRequest<{ message: string; event_id: string; vendor_id: string }>(
      // 1. Corrected URL: Both IDs must be in the path
      `/events/${eventId}/vendors/${vendorId}`, 
      {
        // 2. Correct HTTP Method
        method: 'DELETE',
        // 3. Removed unnecessary body, as all required parameters are in the path
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async getChecklistForEvent(
    eventId: string,
    authToken: string
  ): Promise<EventChecklist> {
    return this.makeRequest<EventChecklist>(
      `/events/${eventId}/checklist`,
      {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async getScheduleForEvent(
    eventId: string,
    authToken: string
  ): Promise<EventSchedule> {
    return this.makeRequest<EventSchedule>(
      `/events/${eventId}/schedule`,
      {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async updateSchedule(
    eventId: string,
    items: TimelineEvent[],
    authToken: string
  ): Promise<EventSchedule> {
    return this.makeRequest<EventSchedule>(
      `/events/${eventId}/schedule`,
      {
        method: 'PUT',
        body: JSON.stringify({ items }),
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async updateChecklistItemStatus(
    checklistId: string,
    itemId: string,
    status: 'pending' | 'in-progress' | 'completed',
    authToken: string
  ): Promise<{ message: string }> {
    return this.makeRequest<{ message: string }>(
      `/checklists/${checklistId}/items/${itemId}/status`,
      {
        method: 'PUT',
        body: JSON.stringify({ status }),
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async extractEventWithChecklist(
    existingEventData: EventExtractResponse | null,
    text: string,
    authToken?: string
  ): Promise<EventWithChecklistResponse> {
    const requestData: EventExtractRequest = {
      text,
      time_now: new Date().toISOString(),
    };

    const headers: Record<string, string> = {};
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`;
    }

    return this.makeRequest<EventWithChecklistResponse>('/events/extract-with-checklist', {
      method: 'POST',
      body: JSON.stringify(requestData),
      headers,
    });
  }

  static async getSuggestedVendors(
    eventId: string,
    authToken: string
  ): Promise<VendorSuggestionsResponse> {
    return this.makeRequest<VendorSuggestionsResponse>(
      `/events/${eventId}/vendors/suggest`,
      {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async saveVendorToEvent(
    eventId: string,
    vendorId: string,
    metadata: {
      added_via: string;
      suggestion_score: number;
      suggestion_id: string;
      estimated_cost_range: string;
    },
    authToken: string
  ): Promise<{
    message: string;
    event_id: string;
    vendor_id: string;
    vendor: any;
  }> {
    return this.makeRequest(`/events/${eventId}/vendors`, {
      method: 'POST',
      body: JSON.stringify({
        vendor_id: vendorId,
        ...metadata
      }),
      headers: {
        'Authorization': `Bearer ${authToken}`,
      },
    });
  }

  static async acceptSuggestedVendor(
    eventId: string,
    vendorId: string,
    authToken: string
  ): Promise<{ message: string; event_id: string; vendor_id: string }> {
    return this.addVendorToEvent(eventId, vendorId, authToken);
  }

  static async removeVendorFromEvent(
    eventId: string,
    vendorId: string,
    authToken: string
  ): Promise<{ message: string }> {
    return this.makeRequest<{ message: string }>(
      `/events/${eventId}/vendors/${vendorId}`,
      {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }

  static async updateVendorNote(
    eventId: string,
    vendorId: string,
    notes: string,
    authToken: string
  ): Promise<{ message: string; vendor: any }> {
    return this.makeRequest<{ message: string; vendor: any }>(
      `/events/${eventId}/vendors/${vendorId}/notes`,
      {
        method: 'PATCH',
        body: JSON.stringify({ notes }),
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
      }
    );
  }
}
