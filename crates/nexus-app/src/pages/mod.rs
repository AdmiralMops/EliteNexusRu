//! Pages shown in the main content area.

pub mod accounts;
pub mod ask;
pub mod bgs;
pub mod bindings;
pub mod carrier;
pub mod cockpit;
pub mod colonisation;
pub mod combat;
pub mod dashboard;
pub mod engineering;
pub mod exobio;
pub mod exploration;
pub mod fleet;
pub mod galaxy_map;
pub mod glare;
pub mod hud;
pub mod kit;
pub mod logbook;
pub mod market;
pub mod mining;
pub mod missions;
pub mod navigation;
pub mod settings;
pub mod stats;
pub mod welcome;
pub mod where_to_get;
pub mod where_to_mine;

use egui_phosphor::regular as icon;
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum Page {
    Ask,
    Dashboard,
    Navigation,
    Exploration,
    Exobiology,
    GalaxyMap,
    Market,
    Mining,
    Colonisation,
    Carrier,
    Engineering,
    Fleet,
    Missions,
    Combat,
    Bgs,
    Logbook,
    Statistics,
    Bindings,
    Hud,
    Accounts,
    Settings,
    /// The UI kit (`--page Kit`): every token and component of docs/DESIGN.md with sample data. Not in the sidebar.
    Kit,
}

impl Page {
    pub const GROUPS: &'static [(&'static str, &'static [Page])] = &[
        ("Cockpit", &[Page::Ask, Page::Dashboard, Page::Navigation]),
        ("Exploration", &[Page::Exploration, Page::Exobiology, Page::GalaxyMap]),
        ("Economy", &[Page::Market, Page::Mining, Page::Colonisation, Page::Carrier]),
        ("Commander", &[Page::Engineering, Page::Fleet, Page::Missions, Page::Combat, Page::Bgs]),
        ("Records", &[Page::Logbook, Page::Statistics]),
        ("System", &[Page::Bindings, Page::Hud, Page::Accounts, Page::Settings]),
    ];
    /// Pages that only `--page` opens.
    pub const HIDDEN: &'static [Page] = &[Page::Kit];

    pub fn label(self) -> &'static str {
        match self {
            Page::Ask => crate::i18n::t("Ask"),
            Page::Dashboard => crate::i18n::t("Dashboard"),
            Page::Navigation => crate::i18n::t("Navigation"),
            Page::Exploration => crate::i18n::t("Exploration"),
            Page::Exobiology => crate::i18n::t("Exobiology"),
            Page::GalaxyMap => crate::i18n::t("Galaxy map"),
            Page::Market => crate::i18n::t("Market"),
            Page::Mining => crate::i18n::t("Mining"),
            Page::Colonisation => crate::i18n::t("Colonisation"),
            Page::Carrier => crate::i18n::t("Fleet carrier"),
            Page::Engineering => crate::i18n::t("Engineering"),
            Page::Fleet => crate::i18n::t("Fleet"),
            Page::Missions => crate::i18n::t("Missions"),
            Page::Combat => crate::i18n::t("Combat"),
            Page::Bgs => crate::i18n::t("BGS & Powerplay"),
            Page::Logbook => crate::i18n::t("Logbook"),
            Page::Statistics => crate::i18n::t("Statistics"),
            Page::Bindings => crate::i18n::t("Bindings"),
            Page::Hud => crate::i18n::t("HUD & cockpit"),
            Page::Accounts => crate::i18n::t("Accounts & sync"),
            Page::Settings => crate::i18n::t("Settings"),
            Page::Kit => crate::i18n::t("UI kit"),
        }
    }

    pub fn icon(self) -> &'static str {
        match self {
            Page::Ask => icon::SPARKLE,
            Page::Dashboard => icon::GAUGE,
            Page::Navigation => icon::NAVIGATION_ARROW,
            Page::Exploration => icon::PLANET,
            Page::Exobiology => icon::PLANT,
            Page::GalaxyMap => icon::GLOBE_HEMISPHERE_WEST,
            Page::Market => icon::CHART_LINE_UP,
            Page::Mining => icon::DIAMONDS_FOUR,
            Page::Colonisation => icon::BUILDINGS,
            Page::Carrier => icon::ANCHOR,
            Page::Engineering => icon::WRENCH,
            Page::Fleet => icon::ROCKET,
            Page::Missions => icon::TARGET,
            Page::Combat => icon::CROSSHAIR,
            Page::Bgs => icon::SCALES,
            Page::Logbook => icon::BOOK_OPEN,
            Page::Statistics => icon::CHART_BAR,
            Page::Bindings => icon::GAME_CONTROLLER,
            Page::Hud => icon::PALETTE,
            Page::Accounts => icon::PLUGS_CONNECTED,
            Page::Settings => icon::GEAR_SIX,
            Page::Kit => icon::SWATCHES,
        }
    }
}
