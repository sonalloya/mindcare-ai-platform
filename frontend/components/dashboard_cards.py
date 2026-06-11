"""
components/dashboard_cards.py — Reusable module card components.

Provides render functions used by all three role dashboards (Student,
Counselor, Admin).  Each card shows an icon, title, description, and
an "Open" button that navigates to the target page via session_state.
"""

import streamlit as st
import session_manager as sm


# ---------------------------------------------------------------------------
# Single Module Card
# ---------------------------------------------------------------------------

def render_module_card(
    icon: str,
    title: str,
    description: str,
    button_label: str,
    button_key: str,
    page_target: str,
    badge: str = "",
    badge_color: str = "#7c3aed",
    disabled: bool = False,
):
    """
    Render one module card inside the current column context.

    Args:
        icon:         Emoji icon for the card.
        title:        Module name.
        description:  One-line description.
        button_label: Label on the action button.
        button_key:   Unique Streamlit key for the button.
        page_target:  Page name to navigate to on click.
        badge:        Optional badge text (e.g. "Phase 3").
        badge_color:  Badge background colour.
        disabled:     If True, button is shown but does nothing (future module).
    """
    with st.container(border=True):
        st.markdown(f"## {icon}")
        
        if badge:
            st.markdown(f"**{title}** &nbsp;`{badge}`")
        else:
            st.markdown(f"**{title}**")
            
        st.markdown(description)
        
        if disabled:
            st.button(button_label, key=button_key, use_container_width=True, disabled=True)
        else:
            if st.button(button_label, key=button_key, use_container_width=True):
                sm.navigate_to(page_target)
                st.rerun()


# ---------------------------------------------------------------------------
# Card Grid — renders a list of card dicts in a responsive 3-column grid
# ---------------------------------------------------------------------------

def render_card_grid(cards: list[dict], key_prefix: str = "card"):
    """
    Render a list of card definitions in a 3-column responsive grid.

    Each dict in *cards* accepts the same keys as render_module_card().

    Args:
        cards:      List of card definition dicts.
        key_prefix: Prefix applied to each button key for uniqueness.
    """
    for row_start in range(0, len(cards), 3):
        row = cards[row_start : row_start + 3]
        cols = st.columns(len(row))
        for col, card in zip(cols, row):
            with col:
                render_module_card(
                    icon=card.get("icon", "📦"),
                    title=card.get("title", "Module"),
                    description=card.get("description", ""),
                    button_label=card.get("button_label", "Open"),
                    button_key=f"{key_prefix}_{card.get('title','').replace(' ', '_').lower()}",
                    page_target=card.get("page_target", "🏠 Dashboard"),
                    badge=card.get("badge", ""),
                    disabled=card.get("disabled", False),
                )
        st.markdown("<br>", unsafe_allow_html=True)
