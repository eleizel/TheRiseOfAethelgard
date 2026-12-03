"""Act introduction lore chronicles displayed on a parchment scroll at each Act's start."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class ActIntro:
    """Lore chronicle shown once per playthrough when an Act begins (or upon Epilogue)."""

    id: str
    order: int
    header_label: str
    title: str
    trigger_quest_id: str | None
    seen_flag: str
    paragraphs: tuple[str, ...]


ACT_INTROS: Final[dict[str, ActIntro]] = {
    "act1": ActIntro(
        id="act1",
        order=1,
        header_label="ACT I",
        title="Ashes on the Frontier",
        trigger_quest_id=None,
        seen_flag="act1_intro_seen",
        paragraphs=(
            "For centuries the High Kingdom of Aethelgard stood beneath the light of the Ancient Wellsprings, guarded by oath and steel. Yet in the frontier woods of Briarwood, a pale corruption known as the Root Blight has begun to twist timber and poison the living earth.",
            "Returning from a grueling three-season border campaign, Rowan and Rachel seek quiet refuge in the village of Oakhaven. Instead they find anxious elders, missing scouts, and roots crawling closer to the hearth.",
            "What first appears a withered woodland sickness will soon cast a shadow reaching far beyond the frontier.",
        ),
    ),
    "act2": ActIntro(
        id="act2",
        order=2,
        header_label="ACT II",
        title="The Hidden Terraforming",
        trigger_quest_id="the_seal_in_the_ashes",
        seen_flag="act2_intro_seen",
        paragraphs=(
            "Embedded within the roots of Briarwood lay the High Prelate's seal—and behind it, dire tidings from the capital: the King is dead without a recognized heir, and Lord Chancellor Vaelor Thorne has ordered the realm's borders sealed.",
            "Breaking through the Council's blockade at Amberfell Pass, Rowan's company descends toward the frontier town of Amberfell, where vanished trappers point deep into the tainted Greywood Mire.",
            "Beyond the mire rise the marble towers of the Lyceum, whose forbidden archives hold the truth behind the Root Blight and the fate of the Ancient Wellsprings.",
        ),
    ),
    "act3": ActIntro(
        id="act3",
        order=3,
        header_label="ACT III",
        title="Bloodline and Broken Faith",
        trigger_quest_id="the_second_wellspring",
        seen_flag="act3_intro_seen",
        paragraphs=(
            "Though the Rift Warden fell beneath the East Wellspring, the sky above Aethelgard now bears a lingering scar—a faint violet aurora shimmering from the Astral Void.",
            "Across the provinces, zealots loyal to the High Prelate put blighted hamlets to the torch in the name of purification, blind to the true design behind the realm's unraveling.",
            "Following records unearthed at the Lyceum, Rowan and his companions climb into the highlands toward the Priory of the Broken Light, where forgotten Sunwarden oaths guard a buried secret of royal blood.",
        ),
    ),
    "act4": ActIntro(
        id="act4",
        order=4,
        header_label="ACT IV",
        title="The Mask of Regency",
        trigger_quest_id="highwatch_spire",
        seen_flag="act4_intro_seen",
        paragraphs=(
            "Highwatch Spire lies quiet, and the High Prelate's dying words echo louder than his zealotry: every purge and blockade was guided by the poisoned counsel of Lord Chancellor Vaelor Thorne.",
            "Behind black-and-gold mourning banners, the High Capital prepares to crown Vaelor as absolute Regent while an astral veil conceals the darkening sky above its walls.",
            "To shatter the masquerade, Rowan must slip beneath the gilded avenues into the Royal Crypts—where the King fell, and where the truth of Aethelgard's rightful heir awaits.",
        ),
    ),
    "act5": ActIntro(
        id="act5",
        order=5,
        header_label="ACT V",
        title="The Rise of Aethelgard",
        trigger_quest_id="trial_of_the_regent",
        seen_flag="act5_intro_seen",
        paragraphs=(
            "Before the stunned nobility of the Grand Audience Hall, the Solar Vigil unmasked Lord Chancellor Vaelor Thorne for what he truly is—an emissary of the Astral Void.",
            "Casting aside his mortal guise, Vaelor fled into the heart of the palace to force open the Primal Wellspring, unleashing astral fissures across the capital's shattered streets.",
            "With crown, blade, and hard-won fellowship united at last, Rowan marches into the storm to seal the breach and claim the dawn of a new age.",
        ),
    ),
    "epilogue": ActIntro(
        id="epilogue",
        order=6,
        header_label="EPILOGUE",
        title="The Dawn of Aethelgard",
        trigger_quest_id="the_terraformed_throne",
        seen_flag="epilogue_intro_seen",
        paragraphs=(
            "With Vaelor Thorne banished from the Primal Wellspring, the violet wound across the heavens closed, and the Root Blight withered to silent ash across the five provinces.",
            "In the sunlit Coronation Hall, Rowan accepted the Crown of Aethelgard alongside Rachel, while the companions who endured the long night stepped forward to rebuild realm, order, and lore.",
            "Thus ended the shadow of the Astral Void, and thus began the Golden Age chronicled in legends yet to come.",
        ),
    ),
}

ACT_INTRO_ORDER: Final[tuple[str, ...]] = (
    "act1",
    "act2",
    "act3",
    "act4",
    "act5",
    "epilogue",
)

ACT_INTRO_BY_COMPLETED_QUEST: Final[dict[str, ActIntro]] = {
    intro.trigger_quest_id: intro
    for intro in ACT_INTROS.values()
    if intro.trigger_quest_id is not None
}


def get_act_intro_by_id(intro_id: str) -> ActIntro | None:
    """Return an ActIntro by its string id."""
    return ACT_INTROS.get(intro_id)


def get_unseen_act_intro_for_quest(
    quest_id: str,
    quest_flags: dict[str, bool],
) -> ActIntro | None:
    """Return the ActIntro triggered by completing quest_id if not yet seen."""
    intro = ACT_INTRO_BY_COMPLETED_QUEST.get(quest_id)
    if intro is None:
        return None
    if quest_flags.get(intro.seen_flag):
        return None
    return intro
