export const plannedEvents = [
  {
    "event": {
      "id": "evt-101",
      "title": "Tech Innovation Summit 2025",
      "date": "November 15, 2025",
      "time": "9:00 AM - 6:00 PM",
      "location": "Silicon Valley Conference Center, San Jose, CA",
      "description": "Annual technology summit featuring keynote speakers, workshops, and networking opportunities.",
      "attendees": 350,
      "maxCapacity": 500,
      "status": "confirmed",
      "organizer": "Alex Martinez",
      "contact": "alex.martinez@techsummit.com",
      "budget": {
        "total": 85000,
        "spent": 52000,
        "remaining": 33000
      },
      "imageUrl": "https://images.unsplash.com/photo-1560523159-94c9d18bcf27?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHx0ZWNobm9sb2d5JTIwY29uZmVyZW5jZSUyMHN1bW1pdHxlbnwxfHx8fDE3NjE4MTgzODN8MA&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
    },
    "tasks": [
      { "id": "task-101", "title": "Book conference venue", "status": "completed", "dueDate": "Aug 1", "assignee": "Alex M." },
      { "id": "task-102", "title": "Confirm keynote speakers", "status": "completed", "dueDate": "Sep 10", "assignee": "Event Team" },
      { "id": "task-103", "title": "Setup registration portal", "status": "in-progress", "dueDate": "Oct 15", "assignee": "IT Team" },
      { "id": "task-104", "title": "Order catering", "status": "pending", "dueDate": "Nov 1", "assignee": "Alex M." },
      { "id": "task-105", "title": "Prepare swag bags", "status": "pending", "dueDate": "Nov 10", "assignee": "Marketing" }
    ],
    "schedule": [
      { "time": "9:00 AM", "title": "Registration & Coffee", "duration": "60 min" },
      { "time": "10:00 AM", "title": "Opening Keynote", "duration": "90 min" },
      { "time": "11:30 AM", "title": "Workshop Sessions", "duration": "120 min" },
      { "time": "1:30 PM", "title": "Lunch & Networking", "duration": "90 min" },
      { "time": "3:00 PM", "title": "Panel Discussions", "duration": "120 min" },
      { "time": "5:00 PM", "title": "Closing Remarks", "duration": "60 min" }
    ],
    "vendors": [
      {
        "id": "v-101",
        "name": "Silicon Valley Conference Center",
        "category": "Venue",
        "rating": 4.7,
        "status": "confirmed",
        "cost": "$15,000",
        "contact": "info@svconference.com"
      },
      {
        "id": "v-102",
        "name": "Gourmet Bites Catering",
        "category": "Catering",
        "rating": 4.8,
        "status": "confirmed",
        "cost": "$18,000",
        "contact": "orders@gourmetbites.com"
      }
    ]
  },
  {
    "event": {
      "id": "evt-102",
      "title": "Holiday Gala 2025",
      "date": "December 20, 2025",
      "time": "6:00 PM - 11:00 PM",
      "location": "Grand Hyatt Ballroom, New York, NY",
      "description": "Annual holiday celebration with dinner, live music, and dancing.",
      "attendees": 200,
      "maxCapacity": 250,
      "status": "confirmed",
      "organizer": "Maria Chen",
      "contact": "maria.chen@company.com",
      "budget": {
        "total": 45000,
        "spent": 28000,
        "remaining": 17000
      },
      "imageUrl": "https://images.unsplash.com/photo-1633528760485-a4fa9ecd037b?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxob2xpZGF5JTIwZ2FsYSUyMGJhbGxyb29tfGVufDF8fHx8MTc2MTgxODM4M3ww&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
    },
    "tasks": [
      { "id": "task-106", "title": "Book ballroom", "status": "completed", "dueDate": "Sep 1", "assignee": "Maria C." },
      { "id": "task-107", "title": "Hire live band", "status": "in-progress", "dueDate": "Nov 1", "assignee": "Entertainment Team" },
      { "id": "task-108", "title": "Send invitations", "status": "in-progress", "dueDate": "Nov 15", "assignee": "Admin" },
      { "id": "task-109", "title": "Arrange gift exchange", "status": "pending", "dueDate": "Dec 10", "assignee": "Maria C." }
    ],
    "schedule": [
      { "time": "6:00 PM", "title": "Cocktail Reception", "duration": "60 min" },
      { "time": "7:00 PM", "title": "Dinner Service", "duration": "90 min" },
      { "time": "8:30 PM", "title": "Awards & Speeches", "duration": "45 min" },
      { "time": "9:15 PM", "title": "Live Music & Dancing", "duration": "105 min" }
    ],
    "vendors": []
  },
  {
    "event": {
      "id": "evt-103",
      "title": "Product Launch Event",
      "date": "October 10, 2025",
      "time": "4:00 PM - 9:00 PM",
      "location": "Innovation Hub, Seattle, WA",
      "description": "Launch event for our new product line with demonstrations and media coverage.",
      "attendees": 180,
      "maxCapacity": 200,
      "status": "confirmed",
      "organizer": "David Park",
      "contact": "david.park@company.com",
      "budget": {
        "total": 55000,
        "spent": 42000,
        "remaining": 13000
      },
      "imageUrl": "https://images.unsplash.com/photo-1505373877841-8d25f7d46678?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxwcm9kdWN0JTIwbGF1bmNoJTIwZXZlbnR8ZW58MXx8fHwxNzYxODE4MzgzfDA&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
    },
    "tasks": [
      { "id": "task-110", "title": "Book venue", "status": "completed", "dueDate": "Aug 15", "assignee": "David P." },
      { "id": "task-111", "title": "Setup product demos", "status": "in-progress", "dueDate": "Oct 5", "assignee": "Product Team" },
      { "id": "task-112", "title": "Invite media", "status": "completed", "dueDate": "Sep 20", "assignee": "PR Team" },
      { "id": "task-113", "title": "Prepare press kits", "status": "pending", "dueDate": "Oct 8", "assignee": "Marketing" }
    ],
    "schedule": [
      { "time": "4:00 PM", "title": "Guest Arrival & Check-in", "duration": "30 min" },
      { "time": "4:30 PM", "title": "Product Unveiling", "duration": "45 min" },
      { "time": "5:15 PM", "title": "Live Demonstrations", "duration": "90 min" },
      { "time": "6:45 PM", "title": "Dinner & Networking", "duration": "135 min" }
    ],
    "vendors": []
  },
  {
    "event": {
      "id": "evt-104",
      "title": "Charity Fundraiser Gala",
      "date": "October 25, 2025",
      "time": "7:00 PM - 11:00 PM",
      "location": "Oceanview Pavilion, Miami, FL",
      "description": "Annual charity gala to raise funds for local education programs.",
      "attendees": 250,
      "maxCapacity": 300,
      "status": "confirmed",
      "organizer": "Jennifer Lopez",
      "contact": "jennifer@charityfund.org",
      "budget": {
        "total": 70000,
        "spent": 48000,
        "remaining": 22000
      },
      "imageUrl": "https://images.unsplash.com/photo-1724167924357-2d5febf3f931?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxjaGFyaXR5JTIwZnVuZHJhaXNlciUyMGdhbGF8ZW58MXx8fHwxNzYxODE4Mzg0fDA&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
    },
    "tasks": [
      { "id": "task-114", "title": "Secure venue", "status": "completed", "dueDate": "Jul 20", "assignee": "Jennifer L." },
      { "id": "task-115", "title": "Arrange auction items", "status": "in-progress", "dueDate": "Oct 10", "assignee": "Fundraising Team" },
      { "id": "task-116", "title": "Send donor invitations", "status": "completed", "dueDate": "Sep 15", "assignee": "Admin" },
      { "id": "task-117", "title": "Hire auctioneer", "status": "pending", "dueDate": "Oct 15", "assignee": "Event Team" }
    ],
    "schedule": [
      { "time": "7:00 PM", "title": "Reception & Silent Auction", "duration": "60 min" },
      { "time": "8:00 PM", "title": "Dinner", "duration": "60 min" },
      { "time": "9:00 PM", "title": "Live Auction", "duration": "90 min" },
      { "time": "10:30 PM", "title": "Closing & Thank You", "duration": "30 min" }
    ],
    "vendors": []
  },
  {
    "event": {
      "id": "evt-105",
      "title": "Team Building Retreat",
      "date": "November 5, 2025",
      "time": "9:00 AM - 5:00 PM",
      "location": "Mountain View Resort, Boulder, CO",
      "description": "Full-day team building activities and workshops for company staff.",
      "attendees": 75,
      "maxCapacity": 100,
      "status": "confirmed",
      "organizer": "Rachel Green",
      "contact": "rachel.green@company.com",
      "budget": {
        "total": 18000,
        "spent": 12500,
        "remaining": 5500
      },
      "imageUrl": "https://images.unsplash.com/photo-1600446020369-d5a277906615?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHx0ZWFtJTIwYnVpbGRpbmclMjByZXRyZWF0fGVufDF8fHx8MTc2MTgxODM4NHww&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
    },
    "tasks": [
      { "id": "task-118", "title": "Book resort", "status": "completed", "dueDate": "Sep 10", "assignee": "Rachel G." },
      { "id": "task-119", "title": "Plan activities", "status": "in-progress", "dueDate": "Oct 20", "assignee": "HR Team" },
      { "id": "task-120", "title": "Arrange transportation", "status": "pending", "dueDate": "Oct 30", "assignee": "Admin" }
    ],
    "schedule": [
      { "time": "9:00 AM", "title": "Arrival & Breakfast", "duration": "60 min" },
      { "time": "10:00 AM", "title": "Team Building Activities", "duration": "120 min" },
      { "time": "12:00 PM", "title": "Lunch", "duration": "60 min" },
      { "time": "1:00 PM", "title": "Workshop Sessions", "duration": "120 min" },
      { "time": "3:00 PM", "title": "Group Reflection & Closing", "duration": "120 min" }
    ],
    "vendors": []
  },
  {
    "event": {
      "id": "evt-106",
      "title": "Art Exhibition Opening",
      "date": "December 5, 2025",
      "time": "6:00 PM - 10:00 PM",
      "location": "Modern Art Gallery, Portland, OR",
      "description": "Opening night for contemporary art exhibition featuring local artists.",
      "attendees": 120,
      "maxCapacity": 150,
      "status": "confirmed",
      "organizer": "Isabella Stone",
      "contact": "isabella@modernartgallery.com",
      "budget": {
        "total": 22000,
        "spent": 15000,
        "remaining": 7000
      },
      "imageUrl": "https://images.unsplash.com/photo-1713779490284-a81ff6a8ffae?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxhcnQlMjBnYWxsZXJ5JTIwZXhoaWJpdGlvbnxlbnwxfHx8fDE3NjE3ODc4MjR8MA&ixlib=rb-4.1.0&q=80&w=1080&utm_source=figma&utm_medium=referral"
    },
    "tasks": [
      { "id": "task-121", "title": "Curate artwork", "status": "completed", "dueDate": "Oct 1", "assignee": "Isabella S." },
      { "id": "task-122", "title": "Setup gallery space", "status": "in-progress", "dueDate": "Nov 30", "assignee": "Gallery Team" },
      { "id": "task-123", "title": "Send press releases", "status": "completed", "dueDate": "Nov 10", "assignee": "Marketing" },
      { "id": "task-124", "title": "Arrange catering", "status": "pending", "dueDate": "Dec 1", "assignee": "Isabella S." }
    ],
    "schedule": [
      { "time": "6:00 PM", "title": "Guest Arrival & Welcome", "duration": "30 min" },
      { "time": "6:30 PM", "title": "Artist Introduction", "duration": "30 min" },
      { "time": "7:00 PM", "title": "Gallery Tour", "duration": "60 min" },
      { "time": "8:00 PM", "title": "Cocktails & Mingling", "duration": "120 min" }
    ],
    "vendors": []
  }
];
