using System;
using UnityEngine;

[Serializable]
public class MapItem
{
	public int levelId;

	public bool lastMap;

	[HideInInspector]
	public string title;

	[HideInInspector]
	public string text;

	public MapResources resources;

	public MapCastleUnits maxUnitsCastle1;

	public MapCastleUnits maxUnitsCastle2;

	public string[] music;

	public MapTimer timer;

	public ComputerBotStart skirmish;

	public ComputerBotPrefs bot;

	public ComputerBotPrefs botPlayer;

	public PlayerResources playerEasy;

	public PlayerResources playerNormal;

	public PlayerResources playerHard;

	public PlayerResources playerNightMare;

	public MapItemBotSkills botSkills;

	public MapItem()
	{
		title = string.Empty;
		text = string.Empty;
	}

	public virtual void publish()
	{
		PlayerPrefsExt.SetString("MapHeader", title);
		PlayerPrefsExt.SetString("MapText", text);
	}
}
