import React, { useState } from 'react';
import { Card } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Star, MapPin, Trash2, Loader2, Edit2, Save, X } from 'lucide-react';
import { Textarea } from './ui/textarea';

interface RegisteredVendorCardProps {
  vendor: {
    vendor_id: string;
    vendor_name: string;
    category: string;
    rating: number;
    location?: string;
    added_at: string;  // ISO datetime
    added_via: string;  // "ai_suggestion" | "manual"
    status: string;
    specialty?: string;
    notes?: string;
  };
  eventId: string;
  onRemove: (vendorId: string) => Promise<void>;
  onNoteUpdate: (vendorId: string, notes: string) => Promise<void>;
}

export function RegisteredVendorCard({ vendor, eventId, onRemove, onNoteUpdate }: RegisteredVendorCardProps) {
  const [isRemoving, setIsRemoving] = useState(false);
  const [isEditingNote, setIsEditingNote] = useState(false);
  const [editedNote, setEditedNote] = useState(vendor.notes || '');
  const [isSavingNote, setIsSavingNote] = useState(false);

  const handleRemove = async () => {
    setIsRemoving(true);
    try {
      await onRemove(vendor.vendor_id);
    } catch (error) {
      console.error('Error removing vendor:', error);
      setIsRemoving(false);
    }
  };

  const handleSaveNote = async () => {
    setIsSavingNote(true);
    try {
      await onNoteUpdate(vendor.vendor_id, editedNote);
      setIsEditingNote(false);
    } catch (error) {
      console.error('Error saving note:', error);
    } finally {
      setIsSavingNote(false);
    }
  };

  const handleCancelEdit = () => {
    setEditedNote(vendor.notes || '');
    setIsEditingNote(false);
  };

  const handleEditNote = () => {
    setIsEditingNote(true);
  };

  const formatAddedDate = (isoString: string): string => {
    try {
      const date = new Date(isoString);
      const formatter = new Intl.DateTimeFormat('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: 'numeric',
        minute: '2-digit',
        hour12: true
      });
      return `Added: ${formatter.format(date)}`;
    } catch {
      return 'Added: Recently';
    }
  };

  const getAddedViaBadge = () => {
    if (vendor.added_via === 'ai_suggestion') {
      return (
        <Badge className="bg-purple-100 text-purple-800 border-purple-300 border">
          Added via AI
        </Badge>
      );
    }
    return (
      <Badge className="bg-gray-100 text-gray-800 border-gray-300 border">
        Added Manually
      </Badge>
    );
  };

  return (
    <Card className="p-4 border-2 border-green-100 bg-white hover:border-green-200 transition-all">
      <div className="flex items-start justify-between gap-4">
        {/* Vendor Info */}
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <h4 className="font-semibold text-lg">{vendor.vendor_name}</h4>
            {getAddedViaBadge()}
          </div>

          {/* Category, Rating, and Location */}
          <div className="flex items-center gap-4 mb-2 text-sm text-gray-600">
            <span className="font-medium capitalize">{vendor.category}</span>
            {vendor.rating > 0 && (
              <div className="flex items-center gap-1">
                <Star size={14} className="text-yellow-500 fill-current" />
                <span>{vendor.rating.toFixed(1)}</span>
              </div>
            )}
            {vendor.location && (
              <div className="flex items-center gap-1">
                <MapPin size={14} />
                <span>{vendor.location}</span>
              </div>
            )}
          </div>

          {/* Specialty */}
          {vendor.specialty && (
            <p className="text-sm text-gray-700 mb-2">
              <span className="font-medium">Specialty:</span> {vendor.specialty}
            </p>
          )}

          {/* Added timestamp */}
          <p className="text-xs text-gray-500">
            {formatAddedDate(vendor.added_at)}
          </p>

          {/* Notes Section */}
          <div className="mt-3 border-t pt-3">
            {isEditingNote ? (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <label className="text-sm font-medium text-gray-700">Note:</label>
                  <span className="text-xs text-gray-500">
                    {editedNote.length}/1000 characters
                  </span>
                </div>
                <Textarea
                  value={editedNote}
                  onChange={(e) => setEditedNote(e.target.value.slice(0, 1000))}
                  placeholder="Add context about your outreach..."
                  className="min-h-[80px] text-sm"
                  disabled={isSavingNote}
                />
                <div className="flex gap-2">
                  <Button
                    onClick={handleSaveNote}
                    disabled={isSavingNote}
                    size="sm"
                    className="bg-green-600 hover:bg-green-700 text-white"
                  >
                    {isSavingNote ? (
                      <>
                        <Loader2 size={14} className="animate-spin mr-1" />
                        Saving...
                      </>
                    ) : (
                      <>
                        <Save size={14} className="mr-1" />
                        Save
                      </>
                    )}
                  </Button>
                  <Button
                    onClick={handleCancelEdit}
                    disabled={isSavingNote}
                    size="sm"
                    variant="outline"
                  >
                    <X size={14} className="mr-1" />
                    Cancel
                  </Button>
                </div>
              </div>
            ) : (
              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-sm font-medium text-gray-700">Note:</label>
                  <Button
                    onClick={handleEditNote}
                    size="sm"
                    variant="ghost"
                    className="h-6 px-2 text-xs text-gray-600 hover:text-gray-900"
                  >
                    <Edit2 size={12} className="mr-1" />
                    {vendor.notes ? 'Edit' : 'Add'}
                  </Button>
                </div>
                {vendor.notes ? (
                  <p className="text-sm text-gray-700 whitespace-pre-wrap bg-gray-50 p-2 rounded border">
                    {vendor.notes}
                  </p>
                ) : (
                  <p className="text-sm text-gray-400 italic">
                    No note added yet. Click "Add" to remember context from your outreach.
                  </p>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Remove Button */}
        <div className="flex flex-col justify-center">
          <Button
            onClick={handleRemove}
            disabled={isRemoving}
            variant="outline"
            className="border-red-300 text-red-700 hover:bg-red-50 hover:border-red-400 flex items-center gap-2"
            size="sm"
          >
            {isRemoving ? (
              <>
                <Loader2 size={16} className="animate-spin" />
                Removing...
              </>
            ) : (
              <>
                <Trash2 size={16} />
                Remove
              </>
            )}
          </Button>
        </div>
      </div>
    </Card>
  );
}

