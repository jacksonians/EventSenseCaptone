import React, { useState, useEffect } from 'react';
import { Card } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Check, X, Star, MapPin, DollarSign, Sparkles, Bookmark, Loader2, AlertCircle, Undo2 } from 'lucide-react';
import { VendorSuggestion } from '../services/eventService';

interface VendorMetadata {
  added_via: 'ai_suggestion';
  suggestion_score: number;
  suggestion_id: string;
  estimated_cost_range: string;
}

interface VendorSuggestionCardProps {
  vendor: VendorSuggestion;
  eventId: string;
  suggestionId: string;
  onSave: (vendorId: string, metadata: VendorMetadata) => Promise<void>;
  onSkip: () => void;
  onUndo?: (vendorId: string) => Promise<void>;
}

export function VendorSuggestionCard({ 
  vendor, 
  eventId,
  suggestionId,
  onSave, 
  onSkip,
  onUndo
}: VendorSuggestionCardProps) {
  const [saveState, setSaveState] = useState<'idle' | 'saving' | 'saved' | 'error'>('idle');
  const [errorMessage, setErrorMessage] = useState<string>('');
  const [isSkipped, setIsSkipped] = useState(false);

  // Auto-fade out after successful save
  useEffect(() => {
    if (saveState === 'saved') {
      const timer = setTimeout(() => {
        setIsSkipped(true);
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [saveState]);

  const handleSave = async () => {
    setSaveState('saving');
    setErrorMessage('');
    
    try {
      const metadata: VendorMetadata = {
        added_via: 'ai_suggestion',
        suggestion_score: vendor.relevance_score,
        suggestion_id: suggestionId,
        estimated_cost_range: vendor.estimated_cost_range
      };
      
      await onSave(vendor.vendor_id, metadata);
      setSaveState('saved');
    } catch (error: any) {
      console.error('Error saving vendor:', error);
      setSaveState('error');
      setErrorMessage(error?.message || 'Failed to save vendor');
    }
  };

  const handleSkip = () => {
    setIsSkipped(true);
    onSkip();
  };

  const handleUndo = async () => {
    if (onUndo) {
      try {
        await onUndo(vendor.vendor_id);
        setSaveState('idle');
      } catch (error) {
        console.error('Error undoing vendor save:', error);
      }
    }
  };

  if (isSkipped) {
    return null;
  }

  const getCostRangeDisplay = (range: string) => {
    switch (range.toLowerCase()) {
      case 'low':
        return '$';
      case 'medium':
        return '$$';
      case 'high':
        return '$$$';
      default:
        return '$$';
    }
  };

  const getRelevanceColor = (score: number) => {
    if (score >= 80) return 'bg-green-100 text-green-800 border-green-300';
    if (score >= 60) return 'bg-blue-100 text-blue-800 border-blue-300';
    return 'bg-gray-100 text-gray-800 border-gray-300';
  };

  return (
    <Card className={`p-4 border-2 transition-all ${
      saveState === 'saving' ? 'border-blue-400 animate-pulse' : 
      saveState === 'saved' ? 'border-green-400' : 
      saveState === 'error' ? 'border-red-400' : 
      'hover:border-gray-400'
    }`}>
      <div className="flex items-start justify-between gap-4">
        {/* Vendor Info */}
        <div className={`flex-1 ${saveState === 'saving' ? 'opacity-70' : ''}`}>
          <div className="flex items-center gap-3 mb-2">
            <h4 className="font-semibold text-lg">{vendor.vendor_name}</h4>
            <Badge className={`border ${getRelevanceColor(vendor.relevance_score)}`}>
              <Sparkles size={12} className="mr-1" />
              {Math.round(vendor.relevance_score)}% Match
            </Badge>
          </div>

          {/* Category and Rating */}
          <div className="flex items-center gap-4 mb-3 text-sm text-gray-600">
            <span className="font-medium capitalize">{vendor.category}</span>
            <div className="flex items-center gap-1">
              <Star size={14} className="text-yellow-500 fill-current" />
              <span>{vendor.rating.toFixed(1)}</span>
            </div>
            {vendor.location && (
              <div className="flex items-center gap-1">
                <MapPin size={14} />
                <span>{vendor.location}</span>
              </div>
            )}
            <div className="flex items-center gap-1">
              <DollarSign size={14} />
              <span>{getCostRangeDisplay(vendor.estimated_cost_range)}</span>
            </div>
          </div>

          {/* Specialty */}
          {vendor.specialty && (
            <p className="text-sm text-gray-700 mb-2">
              <span className="font-medium">Specialty:</span> {vendor.specialty}
            </p>
          )}

          {/* Match Reasons */}
          {vendor.match_reasons && vendor.match_reasons.length > 0 && (
            <div className="mb-3">
              <p className="text-xs font-medium text-gray-500 mb-1">Why this vendor?</p>
              <ul className="space-y-1">
                {vendor.match_reasons.slice(0, 3).map((reason, index) => (
                  <li key={index} className="text-xs text-gray-600 flex items-start gap-1">
                    <span className="text-green-600 mt-0.5">✓</span>
                    <span>{reason}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Availability */}
          {vendor.availability && (
            <p className="text-xs text-gray-500">
              <span className="font-medium">Availability:</span> {vendor.availability}
            </p>
          )}

          {/* Status Banners */}
          {saveState === 'saved' && (
            <div className="mt-3 p-2 bg-green-50 border border-green-300 rounded text-sm text-green-800 flex items-center gap-2">
              <Check size={16} />
              <span>✓ Saved to your event!</span>
            </div>
          )}
          {saveState === 'error' && (
            <div className="mt-3 p-2 bg-red-50 border border-red-300 rounded text-sm text-red-800 flex items-center gap-2">
              <AlertCircle size={16} />
              <span>✗ {errorMessage || 'Failed to save. Try again.'}</span>
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col gap-2">
          {saveState === 'idle' && (
            <>
              <Button
                onClick={handleSave}
                className="bg-gray-800 hover:bg-gray-700 text-white flex items-center gap-2"
                size="sm"
              >
                <Bookmark size={16} />
                Save
              </Button>
              <Button
                onClick={handleSkip}
                variant="outline"
                className="border-gray-300 text-gray-700 hover:bg-gray-100 flex items-center gap-2"
                size="sm"
              >
                <X size={16} />
                Skip
              </Button>
            </>
          )}
          
          {saveState === 'saving' && (
            <>
              <Button
                disabled
                className="bg-blue-600 text-white flex items-center gap-2"
                size="sm"
              >
                <Loader2 size={16} className="animate-spin" />
                Saving...
              </Button>
              <Button
                disabled
                variant="outline"
                className="border-gray-300 text-gray-400"
                size="sm"
              >
                <X size={16} />
                Skip
              </Button>
            </>
          )}
          
          {saveState === 'saved' && (
            <>
              <Button
                disabled
                className="bg-green-600 text-white flex items-center gap-2"
                size="sm"
              >
                <Check size={16} />
                Saved
              </Button>
              {onUndo && (
                <Button
                  onClick={handleUndo}
                  variant="outline"
                  className="border-gray-300 text-gray-700 hover:bg-gray-100 flex items-center gap-2"
                  size="sm"
                >
                  <Undo2 size={16} />
                  Undo
                </Button>
              )}
            </>
          )}
          
          {saveState === 'error' && (
            <>
              <Button
                onClick={handleSave}
                className="bg-blue-600 hover:bg-blue-700 text-white flex items-center gap-2"
                size="sm"
              >
                <AlertCircle size={16} />
                Retry
              </Button>
              <Button
                onClick={handleSkip}
                variant="outline"
                className="border-gray-300 text-gray-700 hover:bg-gray-100 flex items-center gap-2"
                size="sm"
              >
                <X size={16} />
                Skip
              </Button>
            </>
          )}
        </div>
      </div>
    </Card>
  );
}

