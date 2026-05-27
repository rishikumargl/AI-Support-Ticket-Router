"""
Analytics Service

Provides in-memory analytics tracking for processed support tickets.
Since there's no database, this service maintains a simple in-memory store
of metrics that capture ticket processing statistics.

Metrics tracked:
- Total tickets processed
- Distribution by urgency, sentiment, and category
- Routing decisions distribution
- Error tracking
- Processing performance metrics
"""

import time
from typing import Dict, List, Optional
from threading import Lock

class AnalyticsService:
    """Thread-safe in-memory analytics tracker."""

    def __init__(self):
        self._lock = Lock()
        self.tickets = []
        self.errors = []

    def record_ticket(self, analysis: Dict, routing_decision: str, processing_time: float = 0) -> None:
        """
        Record a successfully processed ticket.

        Args:
            analysis: The ticket analysis dict with category, urgency, sentiment
            routing_decision: Where the ticket was routed
            processing_time: Time taken to process in seconds
        """
        with self._lock:
            self.tickets.append({
                'category': analysis.get('category'),
                'urgency': analysis.get('urgency'),
                'sentiment': analysis.get('sentiment'),
                'routing_decision': routing_decision,
                'processing_time': processing_time,
                'timestamp': time.time(),
                'status': 'success'
            })

    def record_error(self, error_message: str, ticket_text: Optional[str] = None) -> None:
        """
        Record a processing error.

        Args:
            error_message: Description of the error
            ticket_text: The ticket that caused the error (optional)
        """
        with self._lock:
            self.errors.append({
                'error': error_message,
                'timestamp': time.time(),
                'ticket_preview': ticket_text[:100] if ticket_text else None
            })

    def get_analytics(self) -> Dict:
        """
        Get comprehensive analytics summary.

        Returns:
            Dictionary with all tracked metrics
        """
        with self._lock:
            if not self.tickets:
                return self._get_empty_analytics()

            total_tickets = len(self.tickets)
            total_errors = len(self.errors)
            total_attempts = total_tickets + total_errors

            success_rate = (total_tickets / total_attempts * 100) if total_attempts > 0 else 0
            error_rate = (total_errors / total_attempts * 100) if total_attempts > 0 else 0

            # Calculate average processing time
            processing_times = [t['processing_time'] for t in self.tickets if t['processing_time'] > 0]
            avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0

            return {
                'total_tickets': total_tickets,
                'total_errors': total_errors,
                'success_rate': success_rate,
                'error_rate': error_rate,
                'avg_processing_time': avg_processing_time,
                'urgency_distribution': self._count_by_field('urgency'),
                'sentiment_distribution': self._count_by_field('sentiment'),
                'category_distribution': self._count_by_field('category'),
                'routing_summary': self._count_by_field('routing_decision'),
                'recent_tickets': self.tickets[-10:],  # Last 10 tickets
                'recent_errors': self.errors[-5:],  # Last 5 errors
            }

    def _count_by_field(self, field_name: str) -> Dict[str, int]:
        """Count occurrences of each value in a field."""
        counts = {}
        for ticket in self.tickets:
            value = ticket.get(field_name)
            if value:
                counts[value] = counts.get(value, 0) + 1
        return counts

    def _get_empty_analytics(self) -> Dict:
        """Return empty analytics structure."""
        return {
            'total_tickets': 0,
            'total_errors': 0,
            'success_rate': 0,
            'error_rate': 0,
            'avg_processing_time': 0,
            'urgency_distribution': {},
            'sentiment_distribution': {},
            'category_distribution': {},
            'routing_summary': {},
            'recent_tickets': [],
            'recent_errors': [],
        }

    def reset(self) -> None:
        """Reset all analytics (useful for testing)."""
        with self._lock:
            self.tickets = []
            self.errors = []

    def get_ticket_count(self) -> int:
        """Get total number of processed tickets."""
        with self._lock:
            return len(self.tickets)

    def get_error_count(self) -> int:
        """Get total number of errors."""
        with self._lock:
            return len(self.errors)


# Global analytics instance
analytics = AnalyticsService()
