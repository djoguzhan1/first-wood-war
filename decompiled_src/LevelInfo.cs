using System;
using UnityEngine;

[Serializable]
public class LevelInfo : MonoBehaviourExt
{
	public Color fogColor;

	public float fogDistanceStart;

	public float fogDistanceEnd;

	public float fogDensity;

	public Color ambientLight;

	public VillageMain[] castles;

	[NonSerialized]
	private static LevelInfo _levelInfo;

	public LevelInfo()
	{
		fogColor = new Color32(byte.MaxValue, byte.MaxValue, byte.MaxValue, byte.MaxValue);
		fogDistanceStart = 50f;
		fogDistanceEnd = 80f;
		fogDensity = 56f;
		ambientLight = new Color32(byte.MaxValue, byte.MaxValue, byte.MaxValue, byte.MaxValue);
	}

	public virtual void Awake()
	{
		_levelInfo = this;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnFirstLoad += OnFirstLoad;
		GlobalEventsExt.OnLoad += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnFirstLoad -= OnFirstLoad;
		GlobalEventsExt.OnLoad -= OnLoad;
	}

	public static VillageMain GetCastle(int index)
	{
		return (index <= _levelInfo.castles.Length - 1) ? _levelInfo.castles[index] : null;
	}

	public virtual void OnFirstLoad()
	{
		setFogProperties();
		GlobalUnitList.unitDataConfig.OnLoad();
		int difficulty = PlayerPrefsExt.GetInt("LevelDifficulty", 0);
		int level = PlayerPrefsExt.GetInt("LastLevel", 0);
		PlayerResources levelResources = Maps.getLevelResources(difficulty, level);
		int levelCastleUnits = Maps.getLevelCastleUnits(1, difficulty, level);
		int levelCastleUnits2 = Maps.getLevelCastleUnits(2, difficulty, level);
		int levelTimer = Maps.getLevelTimer(difficulty, level);
		bool isLastMap = Maps.isLastMap(level);
		Players.setLevelInfo(difficulty, isLastMap, levelTimer, levelResources, levelCastleUnits, levelCastleUnits2, GlobalUnitList.getFirstUnit(), GlobalUnitList.getFirstMagic(), GlobalUnitList.getFirstTower());
	}

	public virtual void OnLoad()
	{
		if ((bool)App.mainCamera)
		{
			App.mainCamera.backgroundColor = fogColor;
		}
	}

	public virtual void setFogProperties()
	{
		RenderSettings.fogColor = fogColor;
		RenderSettings.fogStartDistance = fogDistanceStart;
		RenderSettings.fogEndDistance = fogDistanceEnd;
		RenderSettings.fogDensity = fogDensity;
		RenderSettings.ambientLight = ambientLight;
	}
}
