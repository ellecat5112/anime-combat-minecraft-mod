package dev.animecombat.combat;

import dev.animecombat.core.id.ContentId;

public record ModeState(ContentId power, int stage, long since) {
}
