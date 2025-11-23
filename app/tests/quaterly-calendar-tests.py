from datetime import date

from app.core.calendar import (
    QuarterlyCalendarGenerator,
    generate_revision_dates
)
from app.models.requests import QuarterlyCalendarRule


class TestQuarterlyCalendar:
    def test_quarterly_dates_basic(self):
        """Test basic quarterly date generation."""
        rule = QuarterlyCalendarRule(
            rule_type="Quarterly",
            initial_date="2024-06-01"
        )
        generator = QuarterlyCalendarGenerator(rule, end_date="2025-01-22")
        dates = generator.generate_dates()

        expected = [
            date(2024, 6, 30),
            date(2024, 9, 30),
            date(2024, 12, 31)
        ]
        assert dates == expected

    def test_quarterly_dates_full_year(self):
        """Test quarterly dates spanning a full year."""
        rule = QuarterlyCalendarRule(
            rule_type="Quarterly",
            initial_date="2024-01-01"
        )
        generator = QuarterlyCalendarGenerator(rule, end_date="2025-01-22")
        dates = generator.generate_dates()

        expected = [
            date(2024, 3, 31),
            date(2024, 6, 30),
            date(2024, 9, 30),
            date(2024, 12, 31)
        ]
        assert dates == expected

    def test_quarterly_dates_start_on_quarter_end(self):
        """Test when initial date is a quarter end."""
        rule = QuarterlyCalendarRule(
            rule_type="Quarterly",
            initial_date="2024-03-31"
        )
        generator = QuarterlyCalendarGenerator(rule, end_date="2024-09-30")
        dates = generator.generate_dates()

        # Should include the start date if it's a quarter end
        assert date(2024, 3, 31) in dates
        assert date(2024, 6, 30) in dates
        assert date(2024, 9, 30) in dates

    def test_quarterly_dates_empty_range(self):
        """Test when date range produces no quarters."""
        rule = QuarterlyCalendarRule(
            rule_type="Quarterly",
            initial_date="2025-01-20"
        )
        generator = QuarterlyCalendarGenerator(rule, end_date="2025-01-22")
        dates = generator.generate_dates()

        assert dates == []

    def test_generate_revision_dates_convenience(self):
        """Test the convenience function."""
        rule = QuarterlyCalendarRule(
            rule_type="Quarterly",
            initial_date="2024-10-01"
        )
        dates = generate_revision_dates(rule, end_date="2025-01-22")

        assert date(2024, 12, 31) in dates
