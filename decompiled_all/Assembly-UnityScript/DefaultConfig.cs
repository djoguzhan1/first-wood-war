using System;

public static class DefaultConfig
{
	[NonSerialized]
	public static MapItemBotSkill[] nmSkills = new MapItemBotSkill[18]
	{
		new MapItemBotSkill("units.cost", 10),
		new MapItemBotSkill("units.upgrade.cost", 10),
		new MapItemBotSkill("trebuchet.reload.time", 10),
		new MapItemBotSkill("trebuchet.fire.destroyRadius", 100),
		new MapItemBotSkill("trebuchet.fire.speed", 100),
		new MapItemBotSkill("trebuchet.fire.damage", 200),
		new MapItemBotSkill("towers.cost", 50),
		new MapItemBotSkill("towers.upgrade.cost", 50),
		new MapItemBotSkill("towers.health.lifes", 100),
		new MapItemBotSkill("towers.attack.range", 10),
		new MapItemBotSkill("towers.damage.range", 100),
		new MapItemBotSkill("units.special.value", 10),
		new MapItemBotSkill("units.special.chance", 10),
		new MapItemBotSkill("units.health.lifes", 10),
		new MapItemBotSkill("units.damage.range", 10),
		new MapItemBotSkill("units.movement.speed", 10),
		new MapItemBotSkill("units.attack.range", 10),
		new MapItemBotSkill("units.movement.slowSpeed", 10)
	};
}
