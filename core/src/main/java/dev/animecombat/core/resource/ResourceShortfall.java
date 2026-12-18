package dev.animecombat.core.resource;

import dev.animecombat.core.id.ContentId;

public record ResourceShortfall(ContentId resource, double required, double current) {
}
