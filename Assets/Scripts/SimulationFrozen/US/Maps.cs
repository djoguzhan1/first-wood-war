using System;

[Serializable]
public class Maps : MonoBehaviourExt
{
	public static MapItem getMapInfo(int level)
	{
		MapItem mapItem = new MapItem();
		MapItemConfig mapItemConfig = MapsConfig.getMapInfo(level) as MapItemConfig;
		mapItem.lastMap = mapItemConfig.info.lastMap;
		mapItem.title = mapItemConfig.title;
		mapItem.text = mapItemConfig.text;
		mapItem.levelId = mapItemConfig.info.levelId;
		mapItem.resources = new MapResources(mapItemConfig.info.resources);
		mapItem.maxUnitsCastle1 = mapItemConfig.info.maxUnitsCastle1;
		mapItem.maxUnitsCastle2 = mapItemConfig.info.maxUnitsCastle2;
		mapItem.music = mapItemConfig.info.music;
		mapItem.skirmish = mapItemConfig.info.skirmish;
		mapItem.bot = mapItemConfig.info.bot;
		mapItem.botPlayer = mapItemConfig.info.botPlayer;
		mapItem.playerEasy = mapItemConfig.info.playerEasy;
		mapItem.playerNormal = mapItemConfig.info.playerNormal;
		mapItem.playerHard = mapItemConfig.info.playerHard;
		mapItem.playerNightMare = mapItemConfig.info.playerNightMare;
		mapItem.botSkills = mapItemConfig.info.botSkills;
		mapItem.botSkills.easy = mapItemConfig.info.botSkills.easy;
		mapItem.botSkills.normal = mapItemConfig.info.botSkills.normal;
		mapItem.botSkills.hard = mapItemConfig.info.botSkills.hard;
		mapItem.botSkills.nightMare = ((!mapItemConfig.info.botSkills.nmDefaultSkills) ? mapItemConfig.info.botSkills.nightMare : DefaultConfig.nmSkills);
		mapItem.timer = mapItemConfig.info.timer;
		mapItem.timer.easy = mapItemConfig.info.timer.easy;
		mapItem.timer.normal = mapItemConfig.info.timer.normal;
		mapItem.timer.hard = mapItemConfig.info.timer.hard;
		mapItem.timer.nightMare = mapItemConfig.info.timer.nightMare;
		return mapItem;
	}

	public static bool isLastMap(int level)
	{
		MapItem mapInfo = getMapInfo(level);
		return mapInfo.lastMap;
	}

	public static int getLevelTimer(int difficulty, int level)
	{
		MapItem mapInfo = getMapInfo(level);
		return difficulty switch
		{
			3 => mapInfo.timer.nightMare, 
			2 => mapInfo.timer.hard, 
			1 => mapInfo.timer.normal, 
			_ => mapInfo.timer.easy, 
		};
	}

	public static int getLevelCastleUnits(int castle, int difficulty, int level)
	{
		MapItem mapInfo = getMapInfo(level);
		MapCastleUnits mapCastleUnits = null;
		if (castle == 1)
		{
			mapCastleUnits = mapInfo.maxUnitsCastle1;
		}
		if (castle == 2)
		{
			mapCastleUnits = mapInfo.maxUnitsCastle2;
		}
		return difficulty switch
		{
			3 => mapCastleUnits.nightMare, 
			2 => mapCastleUnits.hard, 
			1 => mapCastleUnits.normal, 
			_ => mapCastleUnits.easy, 
		};
	}

	public static PlayerResources getLevelResources(int difficulty, int level)
	{
		int playTime = Skills.getPlayTime(level, difficulty);
		MapItem mapInfo = getMapInfo(level);
		PlayerResources result;
		switch (difficulty)
		{
		case 3:
			if (playTime > 0)
			{
				mapInfo.resources.nightMare.gold = 0;
				if (mapInfo.resources.nightMareSave1Gold)
				{
					mapInfo.resources.nightMare.gold = 1;
				}
			}
			mapInfo.resources.nightMare.delimiter(playTime);
			result = mapInfo.resources.nightMare;
			break;
		case 2:
			if (playTime > 0)
			{
				mapInfo.resources.hard.gold = 0;
				if (mapInfo.resources.hardSave1Gold)
				{
					mapInfo.resources.hard.gold = 1;
				}
			}
			mapInfo.resources.hard.delimiter(playTime);
			result = mapInfo.resources.hard;
			break;
		case 1:
			if (playTime > 0)
			{
				mapInfo.resources.normal.gold = 0;
				if (mapInfo.resources.normalSave1Gold)
				{
					mapInfo.resources.normal.gold = 1;
				}
			}
			mapInfo.resources.normal.delimiter(playTime);
			result = mapInfo.resources.normal;
			break;
		default:
			if (playTime > 0)
			{
				mapInfo.resources.easy.gold = 0;
				if (mapInfo.resources.easySave1Gold)
				{
					mapInfo.resources.easy.gold = 1;
				}
			}
			mapInfo.resources.easy.delimiter(playTime);
			result = mapInfo.resources.easy;
			break;
		}
		return result;
	}
}
