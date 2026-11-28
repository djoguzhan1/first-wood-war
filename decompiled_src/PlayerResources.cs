using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class PlayerResources
{
	[Serializable]
	public enum ResourceType
	{
		Wood,
		Mana,
		Gold,
		Gems
	}

	public int defaultWood;

	public int defaultGold;

	public int defaultGems;

	public int defaultMana;

	public int defaultLevel;

	[HideInInspector]
	public bool bot;

	private int __wood;

	private int _gold;

	private int _gems;

	private int _mana;

	private int _manaMax;

	private int _woodMax;

	private bool _initedClass;

	private bool mainResources;

	private bool updateState;

	private bool _0024initialized__PlayerResources_0024;

	private int _wood
	{
		get
		{
			return __wood;
		}
		set
		{
			__wood = value;
		}
	}

	public override int level
	{
		get
		{
			return defaultLevel;
		}
		set
		{
			defaultLevel = value;
			update();
		}
	}

	public override int wood
	{
		get
		{
			if (!inited())
			{
				start();
			}
			return _wood;
		}
		set
		{
			if (!inited())
			{
				defaultWood = value;
			}
			else if (woodMax > 0 && value > woodMax)
			{
				value = woodMax;
			}
			_wood = value;
			update();
		}
	}

	public override int gold
	{
		get
		{
			if (!inited())
			{
				start();
			}
			return _gold;
		}
		set
		{
			if (!inited())
			{
				defaultGold = value;
			}
			_gold = value;
			update();
		}
	}

	public override int gems
	{
		get
		{
			if (!inited())
			{
				start();
			}
			return _gems;
		}
		set
		{
			if (!inited())
			{
				defaultGems = value;
			}
			_gems = value;
			update();
		}
	}

	public override int mana
	{
		get
		{
			if (!inited())
			{
				start();
			}
			return _mana;
		}
		set
		{
			if (!inited())
			{
				defaultMana = value;
			}
			_mana = value;
			update();
		}
	}

	public override int manaMax
	{
		get
		{
			if (!inited())
			{
				start();
			}
			return _manaMax;
		}
		set
		{
			_manaMax = value;
		}
	}

	public override int woodMax
	{
		get
		{
			if (!inited())
			{
				start();
			}
			return _woodMax;
		}
		set
		{
			_woodMax = value;
		}
	}

	public PlayerResources(int wood, int mana, int gold, int gems, int level)
	{
		if (!_0024initialized__PlayerResources_0024)
		{
			_0024initialized__PlayerResources_0024 = true;
		}
		stopUpdate();
		this.wood = wood;
		this.gold = gold;
		this.gems = gems;
		this.mana = mana;
		defaultLevel = level;
		startUpdate();
		inited();
	}

	public PlayerResources(PlayerResources res)
	{
		if (!_0024initialized__PlayerResources_0024)
		{
			_0024initialized__PlayerResources_0024 = true;
		}
		stopUpdate();
		wood = res.wood;
		gold = res.gold;
		gems = res.gems;
		mana = res.mana;
		woodMax = res.woodMax;
		defaultLevel = level;
		startUpdate();
		inited();
	}

	public PlayerResources()
	{
		if (!_0024initialized__PlayerResources_0024)
		{
			_0024initialized__PlayerResources_0024 = true;
		}
		stopUpdate();
		wood = defaultWood;
		gold = defaultGold;
		gems = defaultGems;
		mana = defaultMana;
		startUpdate();
		inited();
	}

	private void stopUpdate()
	{
		updateState = false;
	}

	private void startUpdate()
	{
		updateState = true;
		update();
	}

	public static PlayerResources difference(PlayerResources cost1, PlayerResources cost2)
	{
		PlayerResources playerResources = new PlayerResources();
		playerResources.start();
		playerResources.mining(cost1);
		playerResources.spent(cost2);
		return playerResources;
	}

	public virtual bool inited()
	{
		return _initedClass;
	}

	public virtual void delimiter(int k)
	{
		if (k == 0)
		{
			k = 1;
		}
		wood /= k;
		gold /= k;
		gems /= k;
		mana /= k;
	}

	public virtual void spent(int value, ResourceType rType)
	{
		if (!inited())
		{
			start();
		}
		if (rType == ResourceType.Wood)
		{
			wood -= value;
		}
		if (rType == ResourceType.Gold)
		{
			gold -= value;
		}
		if (rType == ResourceType.Gems)
		{
			gems -= value;
		}
		if (rType == ResourceType.Mana)
		{
			mana -= value;
		}
		update();
		if (bot)
		{
		}
	}

	public virtual void spent(PlayerResources cost)
	{
		if (!cost.inited())
		{
			cost.start();
		}
		if (!inited())
		{
			start();
		}
		wood -= cost.wood;
		gold -= cost.gold;
		mana -= cost.mana;
		update();
		if (bot)
		{
		}
	}

	public virtual void mining(PlayerResources cost, float k)
	{
		if (!cost.inited())
		{
			cost.start();
		}
		if (!inited())
		{
			start();
		}
		stopUpdate();
		wood = (int)((float)wood + (float)cost.wood * k);
		gold = (int)((float)gold + (float)cost.gold * k);
		gems = (int)((float)gems + (float)cost.gems * k);
		mana = (int)((float)mana + (float)cost.mana * k);
		if (mana > manaMax)
		{
			mana = manaMax;
		}
		startUpdate();
		update();
	}

	public virtual void mining(PlayerResources cost, PlayerResourcesAddType addType)
	{
		if (!cost.inited())
		{
			cost.start();
		}
		if (!inited())
		{
			start();
		}
		stopUpdate();
		if (addType == PlayerResourcesAddType.AddAll || addType == PlayerResourcesAddType.AddGameResources)
		{
			wood += cost.wood;
			mana += cost.mana;
			if (mana > manaMax)
			{
				mana = manaMax;
			}
		}
		if (addType == PlayerResourcesAddType.AddAll || addType == PlayerResourcesAddType.AddGlobalResources)
		{
			gold += cost.gold;
			gems += cost.gems;
		}
		startUpdate();
	}

	public virtual void mining(PlayerResources cost)
	{
		mining(cost, PlayerResourcesAddType.AddAll);
	}

	public virtual bool canSpent(PlayerResources cost)
	{
		return canSpent(cost, checkOnlyLevel: false);
	}

	public virtual bool canSpent(PlayerResources cost, bool checkOnlyLevel)
	{
		int result;
		if (RuntimeServices.EqualityOperator(cost, null))
		{
			result = 0;
		}
		else
		{
			if (!cost.inited())
			{
				cost.start();
			}
			if (!inited())
			{
				start();
			}
			if (checkOnlyLevel)
			{
				if (cost.level > defaultLevel)
				{
					goto IL_00b2;
				}
				result = 1;
			}
			else
			{
				if (cost.wood > wood || cost.gold > gold || cost.gems > gems || cost.mana > mana || cost.level > defaultLevel)
				{
					goto IL_00b2;
				}
				result = 1;
			}
		}
		goto IL_00b3;
		IL_00b2:
		result = 0;
		goto IL_00b3;
		IL_00b3:
		return (byte)result != 0;
	}

	public virtual void start(PlayerResources resources)
	{
		defaultWood = resources.defaultWood;
		defaultGold = resources.defaultGold;
		defaultGems = resources.defaultGems;
		defaultMana = resources.defaultMana;
		defaultLevel = resources.defaultLevel;
		start();
	}

	public virtual void start()
	{
		stopUpdate();
		wood = defaultWood;
		gold = defaultGold;
		gems = defaultGems;
		mana = defaultMana;
		startUpdate();
		_initedClass = true;
	}

	public virtual void setMain()
	{
		mainResources = true;
	}

	public virtual void update()
	{
		if (updateState && mainResources)
		{
			save();
		}
	}

	private void save()
	{
		if (PlayerPrefsExt.GetInt("ResourcesGold", 0) < _gold)
		{
			GlobalEvents.OnGetNuts(_gold, _gold - PlayerPrefsExt.GetInt("ResourcesGold", 0));
		}
		PlayerPrefsExt.SetInt("ResourcesWood", _wood, PlayerPrefsExt.SetType.SaveGlobal);
		PlayerPrefsExt.SetInt("ResourcesGold", _gold, PlayerPrefsExt.SetType.SaveGlobal);
		PlayerPrefsExt.SetInt("ResourcesGems", _gems, PlayerPrefsExt.SetType.SaveGlobal);
		PlayerPrefsExt.SetInt("ResourcesMana", _mana, PlayerPrefsExt.SetType.SaveGlobal);
		PlayerPrefsExt.SetInt("ResourcesLevel", level, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent);
	}

	public virtual void clear()
	{
		_wood = 0;
		_gold = 0;
		_gems = 0;
		_mana = 0;
	}
}
