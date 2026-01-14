import { useState, useEffect, useMemo } from 'react';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
// The import below is not used in the final code and can be removed, but kept for context if needed:
// import { getCurrentUserToken } from "./services/authService"; 
import { useAuth } from '../hooks/useAuth';
// Using only the necessary icons for the rest of the code
import { Store, Search, Star, MapPin, DollarSign, Heart, Trash2, ArrowUp, ArrowDown } from 'lucide-react';
import { EventService, EventExtractResponse, EventWithChecklistResponse, EventChecklist } from '../services/eventService';
import { auth } from '../config/firebase';

// Define the structure for a single vendor based on your mock data
interface Vendor {
  id: string; // Renamed from vendor_id for consistency with your map key
  name: string;
  category: string;
  rating: number;
  reviews: number;
  location: string;
  priceRange: string; // e.g., '$', '$$', '$$$'
  image: string;
  specialty: string;
  availability: string;
  featured: boolean;
  // Add a calculated property for sorting by price/distance later if needed
  numericPrice?: number;
  calculatedDistance?: number | null; // Can be null if distance can't be calculated
}

// Extend EventExtractResponse to ensure vendor_ids exists (even if null)
interface EventDataWithVendors extends EventExtractResponse {
    vendor_ids: string[] | null;
}

interface VendorMarketplacePageProps {
  onNavigate: (page: string, eventId?: string, eventData?: EventExtractResponse) => void;
  eventId?: string;
  eventData?: EventDataWithVendors | null; // Use the extended interface
}

// Function to convert price range string ('$', '$$', '$$$') to a number
const getNumericPrice = (priceRange: string): number => {
    return priceRange.length;
};

// Placeholder for a distance calculation function. 
// This should be replaced with a proper geo-location service in a real application.
const calculateDistance = (vendorLocation: string, eventLocation: string): number | null => {
    if (!eventLocation || !vendorLocation) return null;

    // Simple mock logic:
    const hash = (s: string) => s.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
    const mockDistance = Math.abs(hash(vendorLocation) - hash(eventLocation)) % 50 + 5; // Distance between 5 and 55
    
    return parseFloat(mockDistance.toFixed(1)); // Return a mock distance in km/miles
};


export function VendorMarketplacePage({ onNavigate, eventId, eventData }: VendorMarketplacePageProps) {
  const [vendors, setVendors] = useState<Vendor[]>([]); // New state for fetched vendors
  const [loading, setLoading] = useState(true); // Loading state
  const [error, setError] = useState<string | null>(null); // Error state
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [authToken, setAuthToken] = useState<string | undefined>(undefined);
  // New state for sorting: criteria and direction
  const [sortCriteria, setSortCriteria] = useState<'rating' | 'price' | 'distance' | null>(null);
  const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('desc'); // Default to descending for rating

  const { user } = useAuth();
  
  // Determine if distance calculation is possible
  const canSortByDistance = !!(eventData && eventData.location && eventData.location.length > 5); // Check for a valid event location

  // Determine if vendor actions (Add/Remove) are possible

  const [canModifyVendors, setCanModifyVendors] = useState(false);


  // --- Fetch Vendors and Auth Token using useEffect ---
  useEffect(() => {
    async function fetchVendorsAndToken() {

      console.log('Fetching vendors for eventId:', eventId);
      console.log('Event data:', eventData);
      // 1. Get Auth Token
      const token = user ? await user.getIdToken() : undefined;
      setAuthToken(token);
      setCanModifyVendors(!!(eventId && token)); // Can modify only if we have both eventId and authToken

      if (!token) {
        // Only set error if we expect vendors but can't auth (e.g., user is logged out)
        // setError('Authentication required to load vendors.');
        // setLoading(false);
        // return;
      }
      
      // 2. Fetch Vendors (only if token is available for the service call)
      setLoading(true);
      setError(null);
      try {
        // Assuming getVendors can handle the auth check internally or via the token arg
        const response: { vendors: Vendor[] } = await EventService.getVendors(auth);
        
        // Normalize vendor data: map vendor_id to id, calculate numericPrice, and calculatedDistance
        const eventLocation = eventData?.location || '';
        const shouldCalculateDistance = canSortByDistance && eventLocation;

        const normalizedVendors = response.vendors.map(v => {
            const id = (v as any).vendor_id || v.id;
            const numericPrice = getNumericPrice(v.priceRange);
            const calculatedDistance = shouldCalculateDistance
                ? calculateDistance(v.location, eventLocation) 
                : null;
            
            return {
                ...v,
                id,
                numericPrice,
                calculatedDistance
            } as Vendor; // Cast to ensure correct type
        });
        setVendors(normalizedVendors);

      } catch (e) {
        console.error('Failed to fetch vendors:', e);
        setError('Failed to load vendors. Please try again.');
      } finally {
        setLoading(false);
      }
    }

    fetchVendorsAndToken();
  }, [user, eventId, eventData, canSortByDistance]); // Depend on 'user', 'eventId', and 'eventData'


  // --- Vendor Categories (derived from fetched vendors) ---
  const categories = useMemo(() => ([
    { id: 'all', name: 'All Categories', count: vendors.length },
    { id: 'venue', name: 'Venues', count: vendors.filter(v => v.category === 'venue').length },
    { id: 'catering', name: 'Catering', count: vendors.filter(v => v.category === 'catering').length },
    { id: 'audio', name: 'Audio/Visual', count: vendors.filter(v => v.category === 'audio').length },
    { id: 'decoration', name: 'Decoration', count: vendors.filter(v => v.category === 'decoration').length },
    { id: 'photography', name: 'Photography', count: vendors.filter(v => v.category === 'photography').length },
    { id: 'transport', name: 'Transportation', count: vendors.filter(v => v.category === 'transport').length }
  ]), [vendors]);
    
  // --- Logic: Check if a vendor is already added ---
  const isVendorAdded = (vendorId: string): boolean => {
    if (!eventData || !eventData.vendor_ids) {
      return false;
    }
    return eventData.vendor_ids.includes(vendorId);
  };

  // --- Logic: Handle Vendor Toggling (Add/Remove) ---
  const handleToggleVendor = async (vendorId: string) => {
    if (!canModifyVendors) {
        console.warn('Cannot toggle vendor: Event ID or Auth Token is missing.');
        return;
    }
    
    const vendor = vendors.find(v => v.id === vendorId);

    if (!vendor) {
        console.error('Vendor not found for ID:', vendorId);
        return;
    }

    const added = isVendorAdded(vendorId);
    
    try {
    if (added) {
      console.log('Removing vendor:', vendor.name);
      await EventService.removeVendorFromEvent(eventId!, vendorId, authToken!);
    } else {
      console.log('Adding vendor:', vendor.name);
      // The backend expects only the vendor ID in the request body.
      // Pass the vendor id (string) instead of the full vendor object.
            await EventService.addVendorToEvent(eventId!, vendor.id, authToken!);
            // After successfully adding a vendor, navigate back to the event page so it can re-fetch event data
            if (eventId) {
              onNavigate('event', eventId);
            }
    }
    } catch (error) {
        console.error(`Failed to ${added ? 'remove' : 'add'} vendor:`, error);
    }
  };


  // --- Sorting Handler ---
  const handleSort = (criteria: 'rating' | 'price' | 'distance') => {
    if (sortCriteria === criteria) {
      // Toggle direction if the same criteria is clicked
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      // Set new criteria and default direction
      setSortCriteria(criteria);
      // Default to descending for rating, ascending for price/distance
      setSortDirection(criteria === 'rating' ? 'desc' : 'asc');
    }
  };


  // --- Filtering and Sorting Logic ---
  const filteredAndSortedVendors = useMemo(() => {
    let result = vendors.filter(vendor => {
        const matchesSearch = vendor.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                            vendor.specialty.toLowerCase().includes(searchQuery.toLowerCase());
        const matchesCategory = selectedCategory === 'all' || vendor.category === selectedCategory;
        return matchesSearch && matchesCategory;
    });

    if (sortCriteria) {
        result.sort((a, b) => {
            let comparison = 0;

            if (sortCriteria === 'rating') {
                // Higher rating first (descending by default)
                comparison = a.rating - b.rating;
            } else if (sortCriteria === 'price') {
                // Lower price first (ascending by default)
                comparison = (a.numericPrice || 0) - (b.numericPrice || 0);
            } else if (sortCriteria === 'distance' && canSortByDistance) {
                // Lower distance first (ascending by default)
                // Use 0 for null/undefined distances to sort them to the end with Infinity logic
                const distA = a.calculatedDistance ?? Infinity;
                const distB = b.calculatedDistance ?? Infinity;
                comparison = distA - distB;
            }

            // Apply direction: negative to reverse order for descending
            return sortDirection === 'asc' ? comparison : -comparison;
        });
    }

    return result;
  }, [vendors, searchQuery, selectedCategory, sortCriteria, sortDirection, canSortByDistance]);


  const getAvailabilityColor = (availability: string) => {
    if (availability === 'Available') return 'bg-green-100 text-green-800 border-green-300';
    if (availability.includes('Limited')) return 'bg-yellow-100 text-yellow-800 border-yellow-300';
    return 'bg-red-100 text-red-800 border-red-300';
  };

  const SortIcon = ({ criteria }: { criteria: 'rating' | 'price' | 'distance' }) => {
    if (sortCriteria === criteria) {
      return sortDirection === 'asc' ? <ArrowUp size={14} className="ml-1" /> : <ArrowDown size={14} className="ml-1" />;
    }
    return null;
  };

  // --- Component Render ---
  return (
    <div className="space-y-8">
      
      {/* Header */}
      <section>
        <div className="flex items-center gap-3 mb-6">
          <Store size={24} className="text-gray-800" />
          <h1>Vendor Marketplace</h1>
        </div>
      </section>

      {/* Search */}
      <section>
        <Card className="p-4 border-2 border-gray-800 bg-white">
          <div className="relative">
            <Search size={20} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <Input
              placeholder="Search vendors, services, or specialties..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 border-2 border-gray-300 focus:border-gray-800"
            />
          </div>
        </Card>
      </section>

      {/* Category Tabs */}
      <section>
        <div className="flex items-center gap-2 overflow-x-auto pb-2">
          {categories.map((category) => (
            <Button
              key={category.id}
              variant={selectedCategory === category.id ? "default" : "outline"}
              size="sm"
              onClick={() => setSelectedCategory(category.id)}
              className={selectedCategory === category.id ? "bg-gray-800 text-white" : ""}
            >
              {category.name} ({category.count})
            </Button>
          ))}
        </div>
      </section>

      {/* Loading, Error, or Vendors */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2>
            {selectedCategory === 'all' ? 'All Vendors' : categories.find(c => c.id === selectedCategory)?.name}
            <span className="text-gray-500 ml-2">({filteredAndSortedVendors.length})</span>
          </h2>
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-600">Sort by:</span>
            
            {/* Sort by Rating Button */}
            <Button 
                variant={sortCriteria === 'rating' ? "default" : "outline"} 
                size="sm"
                onClick={() => handleSort('rating')}
                className={sortCriteria === 'rating' ? "bg-gray-800 text-white" : ""}
            >
                Rating <SortIcon criteria="rating" />
            </Button>
            
            {/* Sort by Price Button */}
            <Button 
                variant={sortCriteria === 'price' ? "default" : "outline"} 
                size="sm"
                onClick={() => handleSort('price')}
                className={sortCriteria === 'price' ? "bg-gray-800 text-white" : ""}
            >
                Price <SortIcon criteria="price" />
            </Button>
            
            {/* Sort by Distance Button - Conditional Logic */}
            <Button 
                variant={sortCriteria === 'distance' ? "default" : "outline"} 
                size="sm"
                onClick={() => handleSort('distance')}
                disabled={!canSortByDistance} // Disable if event location is not valid
                title={!canSortByDistance ? "Event location required to calculate distance" : "Sort by Distance"}
                className={!canSortByDistance ? 'opacity-50 text-gray-400 cursor-not-allowed' : (sortCriteria === 'distance' ? "bg-gray-800 text-white" : "")}
            >
                Distance <SortIcon criteria="distance" />
            </Button>
          </div>
        </div>

        {/* Display Loading State */}
        {loading && (
          <div className="text-center p-8 text-gray-500">
            <svg className="animate-spin h-5 w-5 mr-3 inline text-gray-800" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Loading vendors...
          </div>
        )}

        {/* Display Error State */}
        {error && (
          <div className="text-center p-8 text-red-600 border border-red-300 bg-red-50 rounded-lg">
            {error}
          </div>
        )}

        {/* Display Vendors */}
        {!loading && !error && filteredAndSortedVendors.length === 0 && (
            <div className="text-center p-8 text-gray-500">
              No vendors found matching your criteria.
            </div>
        )}

        {!loading && !error && filteredAndSortedVendors.length > 0 && (
          <div className="grid grid-cols-2 gap-4">
            {filteredAndSortedVendors.map((vendor) => {
                const isAdded = isVendorAdded(vendor.id);
                
                return (
              <Card 
                key={vendor.id} 
                className="p-4 border-2 border-gray-800 bg-white hover:bg-gray-50 transition-colors"
              >
                <div className="space-y-3">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <h3>{vendor.name}</h3>
                        {vendor.featured && (
                          <Badge className="bg-yellow-100 text-yellow-800 border-yellow-300 text-xs">
                            Featured
                          </Badge>
                        )}
                      </div>
                      <p className="text-sm text-gray-600">{vendor.specialty}</p>
                    </div>
                    <Button variant="ghost" size="icon">
                      <Heart size={16} />
                    </Button>
                  </div>

                  <div className="flex items-center gap-4">
                    <div className="flex items-center gap-1">
                      <Star size={14} className="text-yellow-500 fill-current" />
                      <span className="text-sm">{vendor.rating}</span>
                      <span className="text-sm text-gray-500">({vendor.reviews})</span>
                    </div>
                    <Badge className={`border ${getAvailabilityColor(vendor.availability)} text-xs`}>
                      {vendor.availability}
                    </Badge>
                  </div>

                  <div className="flex items-center justify-between text-sm text-gray-600">
                    <div className="flex items-center gap-1">
                      <MapPin size={14} />
                      {/* Display distance if available, otherwise location */}
                      <span>
                        {vendor.calculatedDistance !== null && canSortByDistance
                          ? `${vendor.calculatedDistance} mi` // or km
                          : vendor.location}
                      </span>
                    </div>
                    <div className="flex items-center gap-1">
                      <DollarSign size={14} />
                      <span>{vendor.priceRange}</span>
                    </div>
                  </div>

                  {/* Dual Buttons */}
                  <div className="flex gap-2 mt-2">
                    <Button
                      className="flex-1 bg-gray-800 hover:bg-gray-700 text-white"
                      size="sm"
                      onClick={() => onNavigate(`vendor/${vendor.id}`)}
                    >
                      Vendor Website
                    </Button>
                    <Button
                      // Conditional logic to disable if eventId or authToken is missing
                      disabled={!canModifyVendors} 
                      title={!canModifyVendors ? 'Save event details to enable vendor actions' : (isAdded ? 'Remove from event' : 'Add to event')}
                      
                      // Conditionally style
                      className={`flex-1 ${isAdded ? 'bg-red-600 hover:bg-red-500' : 'bg-dark-blue hover:bg-blue-100'} text-white 
                                ${!canModifyVendors ? 'opacity-50 cursor-not-allowed' : ''}`}
                      size="sm"
                      onClick={() => handleToggleVendor(vendor.id)}
                    >
                      {isAdded ? (
                        <>
                            <Trash2 size={16} className="mr-1" />
                            Remove
                        </>
                      ) : (
                          'Add Vendor'
                      )}
                    </Button>
                  </div>
                </div>
              </Card>
            )})}
          </div>
        )}
      </section>
    </div>
  );
}