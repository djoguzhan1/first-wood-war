using System;
using Boo.Lang;
using Boo.Lang.Runtime;

[Serializable]
public class PlayerInfo : MonoBehaviourExt
{
	[NonSerialized]
	public static PlayerResources resources;

	public virtual void Awake()
	{
		resources = new PlayerResources();
		resources.start();
	}

	public static int getLevelGems(int level)
	{
		int num = 0;
		for (int i = 1; i < level; i++)
		{
			num += i * 5;
		}
		return num + 45 * level;
	}

	private static void checkLevelNext(ICallable onLevelUp)
	{
		int level = getLevel();
		int gems = resources.gems;
		int num = level + 1;
		int levelGems = getLevelGems(num);
		int num2 = 0;
		for (int i = 0; i < num; i++)
		{
			num2 += getLevelGems(i);
		}
		gems -= num2;
		if (gems >= levelGems)
		{
			PlayerPrefsExt.SetIntSecure("PlayerLevel", num);
			if (!RuntimeServices.EqualityOperator(onLevelUp, null))
			{
				onLevelUp.Call(new object[0]);
			}
			GlobalEvents.OnLevelUp(num);
			checkLevelNext(onLevelUp);
			PlayerPrefsExt.SetInt("PlayerLevelUp", 1);
		}
		else
		{
			if (gems < 0)
			{
				gems = 0;
			}
			PlayerPrefsExt.SetIntSecure("PlayerSkillPoints", gems);
			PlayerPrefsExt.SetIntSecure("PlayerLevelNextGems", levelGems);
		}
		resources.level = getLevel();
	}

	public static int getLevel()
	{
		return PlayerPrefsExt.GetIntSecure("PlayerLevel", 0);
	}

	public static void checkLevel(PlayerResources miningOnLevel, ICallable onLevelUp)
	{
		addMiningResources(miningOnLevel);
		GlobalEvents.OnLevelUpGain(miningOnLevel.gems);
		checkLevel(onLevelUp);
	}

	public static void checkLevel()
	{
		checkLevel(null);
	}

	public static void checkLevel(ICallable onLevelUp)
	{
		PlayerPrefsExt.SetInt("PlayerLevelUp", 0);
		checkLevelNext(onLevelUp);
	}

	public static void addMiningResources(PlayerResources miningOnLevel)
	{
		miningOnLevel.wood = 0;
		miningOnLevel.mana = 0;
		addResources(miningOnLevel);
	}

	public static void addResources(PlayerResources resources)
	{
		addResources(resources, PlayerResourcesAddType.AddAll);
	}

	public static void addResources(PlayerResources resources, PlayerResourcesAddType addType)
	{
		PlayerInfo.resources.mining(resources, addType);
		PlayerInfo.resources.update();
	}

	public static void spentResources(PlayerResources resources)
	{
		PlayerInfo.resources.spent(resources);
		PlayerInfo.resources.update();
	}

	public static void setupResources(PlayerResources resources)
	{
		PlayerInfo.resources.start(resources);
		PlayerInfo.resources.setMain();
		PlayerInfo.resources.update();
	}
}
