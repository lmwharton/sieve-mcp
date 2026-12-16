"""Deck-page references are passed through and never invented."""

import unittest
from unittest.mock import patch

from sieve_mcp import server


_PAGE_KEYS = ("deck_page", "page", "page_number", "source_page")


class DeckPageReferenceTests(unittest.IsolatedAsyncioTestCase):
    """A paged result keeps its pages. An unpaged result gains none."""

    async def test_paginated_fixture_keeps_the_deck_page(self) -> None:
        """A result that already names a deck page is returned unchanged."""
        fixture = {
            "company_name": "Cedar Lattice",
            "illustrative": True,
            "claims": [
                {
                    "text": "Illustrative claim from a paged deck.",
                    "deck_page": 3,
                }
            ],
        }

        with patch.object(server.client, "results", return_value=fixture):
            result = await server.sieve_results("illustrative-paged")

        self.assertEqual(result, fixture)
        self.assertEqual(result["claims"][0]["deck_page"], 3)

    async def test_unpaginated_result_does_not_invent_a_page(self) -> None:
        """Pasted deck text with no page marker does not gain a page."""
        fixture = {
            "company_name": "Cedar Lattice",
            "illustrative": True,
            "claims": [
                {"text": "Pasted deck text with no page marker."},
            ],
        }

        with patch.object(server.client, "results", return_value=fixture):
            result = await server.sieve_results("illustrative-unpaged")

        self.assertEqual(result, fixture)
        for claim in result["claims"]:
            for key in _PAGE_KEYS:
                self.assertNotIn(key, claim)

    def test_client_instructions_do_not_promise_a_page_for_every_claim(self) -> None:
        """Page references are conditional. Missing sources are not flagged here."""
        instructions = server.mcp.instructions or ""
        self.assertIn("Shows deck-page references when available", instructions)
        self.assertNotIn("flags missing sources", instructions)
        self.assertNotIn("tied to the deck page", instructions)
        self.assertNotIn("ties each claim", instructions.lower())
