"""Binary sensor entities for Nilan CTS700."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, ROLE_AIR9, ROLE_COMPACT
from .coordinator import NilanDataUpdateCoordinator
from .entity import NilanEntity


@dataclass(frozen=True, kw_only=True)
class NilanBinarySensorDescription(BinarySensorEntityDescription):
    """Describe a Nilan binary sensor."""

    role: str
    address: int


ALARM_CODES: dict[int, str] = {
    22505: "Fejl i intern database",
    22507: "Skift udeluftfilter",
    22508: "Skift udsugningsfilter",
    22512: "Overophedning i el-eftervarmeflade",
    22514: "Frostrisiko i eftervarmeflade",
    22515: "Forhøjet frostrisiko i eftervarmeflade",
    22516: "Høj frostrisiko i eftervarmeflade",
    22518: "For mange kompressorstarter",
    22519: "Fejl ved opstart af software",
    22520: "Afrimningstid overskredet",
    22521: "Brandindgang aktiveret",
    22524: "Opstart af funktion tog for lang tid",
    22529: "Kommunikation med slave-enhed tabt",
    22531: "Afrimningsfejl",
    22541: "Frostsikring",
    22544: "Anodefejl i varmtvandsbeholder",
    22546: "Anti-legionella fejlede",
    22547: "Afrimningsfejl (advarsel)",
    22549: "Kompressor højtryksalarm",
    22562: "Fejl i databaseparametre",
    22565: "Slave-enhed har skiftet type",
    22566: "Kompressor højtryksfejl",
    22567: "Kompressor lavtryksfejl",
    22568: "Driftskonflikt i systemet",
    22569: "Læk i brinekreds (BAH)",
    22573: "T16/T17 for lav under afrimning",
    22574: "Brinelæk i jordkreds",
    22575: "Følerfejl",
    22577: "Alvorlig klixonfejl",
    22578: "Klixonfejl (advarsel)",
    22579: "Højtryksadvarsel",
    22580: "Fordampertemperatur for lav",
}


BINARY_SENSORS: tuple[NilanBinarySensorDescription, ...] = (
    NilanBinarySensorDescription(
        key="nilan_bypass_open",
        name="Nilan bypass åben",
        role=ROLE_COMPACT,
        address=21773,
    ),
    NilanBinarySensorDescription(
        key="nilan_compressor_active",
        name="Nilan kompressor aktiv",
        role=ROLE_COMPACT,
        address=21775,
    ),
    NilanBinarySensorDescription(
        key="nilan_user_program_1_active",
        name="Nilan brugerprogram 1 aktivt",
        role=ROLE_COMPACT,
        address=21780,
    ),
    NilanBinarySensorDescription(
        key="nilan_user_program_2_active",
        name="Nilan brugerprogram 2 aktivt",
        role=ROLE_COMPACT,
        address=21781,
    ),
    NilanBinarySensorDescription(
        key="nilan_hot_water_electric_supplement_active",
        name="Nilan eltilskud til varmt vand aktivt",
        role=ROLE_COMPACT,
        address=21788,
    ),
    NilanBinarySensorDescription(
        key="nilan_alarm_active",
        name="Nilan alarm aktiv",
        role=ROLE_COMPACT,
        address=22490,
        device_class=BinarySensorDeviceClass.PROBLEM,
    ),
    NilanBinarySensorDescription(
        key="nilan_air_circulation_pump_active",
        name="Nilan AIR cirkulationspumpe aktiv",
        role=ROLE_AIR9,
        address=21903,
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    NilanBinarySensorDescription(
        key="nilan_air_central_heating_pump_active",
        name="Nilan AIR centralvarmepumpe aktiv",
        role=ROLE_AIR9,
        address=21904,
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    NilanBinarySensorDescription(
        key="nilan_air_buffer_supplement_active",
        name="Nilan AIR eltilskud til buffertank aktivt",
        role=ROLE_AIR9,
        address=21913,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Nilan binary sensors."""
    coordinator: NilanDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NilanBinarySensor(coordinator, description)
        for description in BINARY_SENSORS
        if description.role != ROLE_AIR9 or coordinator.api.use_air9
    )


class NilanBinarySensor(NilanEntity, BinarySensorEntity):
    """Representation of a Nilan binary sensor."""

    entity_description: NilanBinarySensorDescription

    def __init__(
        self,
        coordinator: NilanDataUpdateCoordinator,
        description: NilanBinarySensorDescription,
    ) -> None:
        """Initialize the binary sensor."""
        NilanEntity.__init__(
            self,
            coordinator,
            name=description.name or description.key,
            unique_id=description.key,
            role=description.role,
            address=description.address,
        )
        self.entity_description = description

    @property
    def extra_state_attributes(self):
        """List the active alarm codes on the alarm sensor."""
        if self.entity_description.key != "nilan_alarm_active":
            return None
        data = self.coordinator.data or {}
        return {
            "alarmer": [
                f"ID{address - 22500:03d} {text}"
                for address, text in ALARM_CODES.items()
                if data.get((ROLE_COMPACT, address))
            ]
        }

    @property
    def is_on(self) -> bool | None:
        """Return true when the register is non-zero."""
        value = self.raw_value()
        return None if value is None else bool(value)
