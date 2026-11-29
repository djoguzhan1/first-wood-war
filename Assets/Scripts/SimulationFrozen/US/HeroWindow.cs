using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class HeroWindow : MonoBehaviourExt
{
	[Serializable]
	public enum Type
	{
		Skills,
		Upgrades,
		Map
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showEffect_00241210 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal UIDragPanelContents _0024uiDragPanel_00241211;

			internal float _0024top_00241212;

			internal HeroWindow _0024self__00241213;

			public _0024(HeroWindow self_)
			{
				_0024self__00241213 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024uiDragPanel_00241211 = ((UIDragPanelContents)_0024self__00241213.container.GetComponent(typeof(UIDragPanelContents))) as UIDragPanelContents;
					_0024top_00241212 = 0f;
					if (_0024self__00241213.type == Type.Skills)
					{
						result = (Yield(2, new WaitForSeconds(2f)) ? 1 : 0);
						break;
					}
					goto IL_0112;
				case 2:
					_0024self__00241213.StartCoroutine_Auto(_0024self__00241213.currentSkillItem.showEffectView());
					_0024top_00241212 = _0024self__00241213.currentSkillItem.transform.parent.parent.localPosition.y + _0024self__00241213.currentSkillItem.transform.localPosition.y;
					_0024uiDragPanel_00241211.draggablePanel.SetDragAmount(0f, 0f, updateScrollbars: false);
					_0024uiDragPanel_00241211.draggablePanel.MoveRelative(new Vector3(0f, 0f - _0024top_00241212 - 100f, 0f));
					goto IL_0112;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0112:
					if (_0024self__00241213.type == Type.Upgrades)
					{
					}
					Misc.StartWidgets(_0024self__00241213.cancelButton);
					Misc.StartWidgets(_0024self__00241213.okButton);
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal HeroWindow _0024self__00241214;

		public _0024showEffect_00241210(HeroWindow self_)
		{
			_0024self__00241214 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241214);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024doYes_00241215 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal HeroWindow _0024self__00241216;

			public _0024(HeroWindow self_)
			{
				_0024self__00241216 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if ((!(_0024self__00241216.currentSkillItem == null) || _0024self__00241216.type != Type.Skills) && !_0024self__00241216.userWasToday())
					{
						if (PlayerInfo.resources.canSpent(new PlayerResources(0, 0, _0024self__00241216.cost, 0, 0)))
						{
							if (PlayerPrefsExt.GetInt("Temp.statistic.herowindow.nomoney", 0) == 1)
							{
								Analytics.logEvent("Sales master", new Hash { { "Result", "Yes, after shop" } });
							}
							else
							{
								Analytics.logEvent("Sales master", new Hash { { "Result", "Yes, i have money" } });
							}
							PlayerPrefsExt.SetInt("Temp.statistic.herowindow.nomoney", 0);
							_0024self__00241216.updateToday();
							if (_0024self__00241216.type == Type.Skills)
							{
								Service.user.properties.subValue("ResourcesGold", _0024self__00241216.cost);
								Service.RegisterUser(Skills.onRegisterUser);
								PlayerInfo.spentResources(new PlayerResources(0, 0, _0024self__00241216.cost, 0, 0));
								Debug.Log(_0024self__00241216.currentSkillItem.currentStep + "<" + _0024self__00241216.currentSkillItem.maxSteps);
								goto case 2;
							}
							goto IL_0232;
						}
						PlayerPrefsExt.SetInt("Temp.statistic.herowindow.nomoney", 1);
						PlayerPrefsExt.SetString("Temp.shop.name", "SalesMaster" + _0024self__00241216.type.ToString());
						ShopMain.NoMoney();
					}
					goto case 1;
				case 2:
					if (_0024self__00241216.currentSkillItem.currentStep < _0024self__00241216.currentSkillItem.maxSteps)
					{
						_0024self__00241216.currentSkillItem.addValue();
						_0024self__00241216.currentSkillItem.save();
						_0024self__00241216.currentSkillItem.updateValues();
						result = (Yield(2, new WaitForSeconds(0.1f)) ? 1 : 0);
						break;
					}
					goto IL_0232;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0232:
					if (_0024self__00241216.type == Type.Upgrades)
					{
						(((UpgradesMain)_0024self__00241216.container.GetComponent(typeof(UpgradesMain))) as UpgradesMain).UnlockCurrentUnit(new PlayerResources(0, 0, _0024self__00241216.cost, 0, 0));
					}
					_0024self__00241216.window.doContentTween(forward: false);
					_0024self__00241216.refreshValues();
					PlayerPrefs.Save();
					_0024self__00241216.window.heroIsSomething = false;
					_0024self__00241216.isSomething = false;
					_0024self__00241216.shown = false;
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal HeroWindow _0024self__00241217;

		public _0024doYes_00241215(HeroWindow self_)
		{
			_0024self__00241217 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241217);
		}
	}

	public string localizationKey;

	public string containerTag;

	public UILabel textLabel;

	public GameObject cancelButton;

	public GameObject okButton;

	public Type type;

	public Window window;

	private GameObject container;

	private int cost;

	private UnitDataBranchItem currentUpgradeItem;

	private SkillItem currentSkillItem;

	private bool _shown;

	public bool isSomething;

	public bool inited;

	public virtual bool shown
	{
		get
		{
			return _shown;
		}
		private set
		{
			_shown = value;
		}
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnUnitMenuUnlock += OnUnitMenuUnlock;
		GlobalEventsExt.OnSkillMenuUp += OnSkillMenuUp;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnUnitMenuUnlock -= OnUnitMenuUnlock;
		GlobalEventsExt.OnSkillMenuUp -= OnSkillMenuUp;
	}

	public virtual void OnUnitMenuUnlock()
	{
		if (type == Type.Upgrades)
		{
			refreshWindow();
		}
	}

	public virtual void OnSkillMenuUp()
	{
		if (type == Type.Skills)
		{
			refreshWindow();
		}
	}

	public virtual void Start()
	{
		if (window == null)
		{
			window = ((Window)GetComponent(typeof(Window))) as Window;
		}
		window.lockBackground();
		window.setBackgroundInactive();
		window.OnEvent = new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(onDoEvent));
		window.OnShow = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(onShowEvent));
		container = GameObject.FindWithTag(containerTag);
		refreshWindow();
		PlayerPrefsExt.SetInt("Temp.statistic.herowindow.nomoney", 0);
	}

	private void onShowEvent()
	{
		if (PlayerPrefsExt.GetInt("Level3Completed", 0) == 0)
		{
			window.hideAll();
		}
	}

	private void refreshWindow()
	{
		if (refreshValues())
		{
			window.doContentTween(forward: true);
		}
	}

	private bool refreshValues()
	{
		inited = false;
		isSomething = false;
		int result = 0;
		int num = 0;
		int.TryParse(Localization.instance.Get("HeroWindow." + localizationKey + ".count"), out result);
		string text = Localization.instance.Get("HeroWindow." + localizationKey + ".text." + UnityEngine.Random.Range(0, result));
		if (type == Type.Skills)
		{
			SkillItem skillItem = null;
			num = 0;
			IEnumerator enumerator = container.GetComponentsInChildren(typeof(SkillItem), includeInactive: true).GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is SkillItem))
				{
					obj = RuntimeServices.Coerce(obj, typeof(SkillItem));
				}
				skillItem = (SkillItem)obj;
				if (skillItem.currentStep <= 2)
				{
					num++;
				}
			}
		}
		UnitDataBranchItem[] list = default(UnitDataBranchItem[]);
		if (type == Type.Upgrades)
		{
			UnitDataBranchItem unitDataBranchItem = null;
			UnitDataBranchType unitDataBranchType = default(UnitDataBranchType);
			list = (((UpgradesMain)container.GetComponent(typeof(UpgradesMain))) as UpgradesMain).getList();
			num = 0;
			IEnumerator enumerator2 = list.GetEnumerator();
			while (enumerator2.MoveNext())
			{
				object obj2 = enumerator2.Current;
				if (!(obj2 is UnitDataBranchItem))
				{
					obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranchItem));
				}
				unitDataBranchItem = (UnitDataBranchItem)obj2;
				unitDataBranchType = unitDataBranchItem.type;
				if (unitDataBranchItem.isEnabledNode(unitDataBranchType) && !unitDataBranchItem.isBought(unitDataBranchType) && !PlayerInfo.resources.canSpent(unitDataBranchItem.getUpgradeCost(unitDataBranchType, inGame: false), checkOnlyLevel: true) && PlayerInfo.resources.gold < getHeroCost(unitDataBranchItem))
				{
					num++;
				}
			}
		}
		Misc.StopWidgets(cancelButton);
		Misc.StopWidgets(okButton);
		int result2;
		if (num == 0 || userWasToday())
		{
			int.TryParse(Localization.instance.Get("HeroWindow." + localizationKey + ".count.no"), out result);
			textLabel.text = Localization.instance.Get("HeroWindow." + localizationKey + ".text.no." + UnityEngine.Random.Range(0, result));
			textLabel.supportEncoding = true;
			window.doContentTween(forward: false);
			window.heroIsSomething = false;
			isSomething = false;
			shown = true;
			inited = true;
			result2 = 0;
		}
		else
		{
			int num2 = UnityEngine.Random.Range(1, num);
			if (type == Type.Skills)
			{
				cost = UnityEngine.Random.Range(15, 25);
				num = 0;
				IEnumerator enumerator3 = container.GetComponentsInChildren(typeof(SkillItem), includeInactive: true).GetEnumerator();
				while (enumerator3.MoveNext())
				{
					object obj3 = enumerator3.Current;
					if (!(obj3 is SkillItem))
					{
						obj3 = RuntimeServices.Coerce(obj3, typeof(SkillItem));
					}
					SkillItem skillItem = (SkillItem)obj3;
					if (skillItem.currentStep <= 2)
					{
						num++;
						if (num2 == num)
						{
							currentSkillItem = skillItem;
							text = text.Replace("##", currentSkillItem.getTitle());
							text = text.Replace("%%", cost.ToString());
							break;
						}
					}
				}
			}
			if (type == Type.Upgrades)
			{
				num = 0;
				IEnumerator enumerator4 = list.GetEnumerator();
				while (enumerator4.MoveNext())
				{
					object obj4 = enumerator4.Current;
					if (!(obj4 is UnitDataBranchItem))
					{
						obj4 = RuntimeServices.Coerce(obj4, typeof(UnitDataBranchItem));
					}
					UnitDataBranchItem unitDataBranchItem = (UnitDataBranchItem)obj4;
					UnitDataBranchType unitDataBranchType = unitDataBranchItem.type;
					if (unitDataBranchItem.isEnabledNode(unitDataBranchType) && !unitDataBranchItem.isBought(unitDataBranchType) && !PlayerInfo.resources.canSpent(unitDataBranchItem.getUpgradeCost(unitDataBranchType, inGame: false), checkOnlyLevel: true) && PlayerInfo.resources.gold < getHeroCost(unitDataBranchItem))
					{
						num++;
						if (num2 == num)
						{
							currentUpgradeItem = unitDataBranchItem;
							cost = getHeroCost(unitDataBranchItem);
							text = text.Replace("##", currentUpgradeItem.title);
							text = text.Replace("%%", cost.ToString());
							setupUnit();
							break;
						}
					}
				}
			}
			textLabel.text = text;
			textLabel.supportEncoding = true;
			StartCoroutine(showEffect());
			window.heroIsSomething = true;
			isSomething = true;
			shown = true;
			inited = true;
			result2 = 1;
		}
		return (byte)result2 != 0;
	}

	private int getHeroCost(UnitDataBranchItem item)
	{
		PlayerResources upgradeCost = item.getUpgradeCost(item.type, inGame: false);
		int gold = upgradeCost.gold;
		if (upgradeCost.level <= PlayerInfo.resources.level)
		{
			gold -= UnityEngine.Random.Range(3, 5);
			if (gold <= 2)
			{
				cost = 2;
			}
		}
		else
		{
			gold += UnityEngine.Random.Range(5, 7) * (upgradeCost.level - PlayerInfo.resources.level);
		}
		return gold;
	}

	private void setupUnit()
	{
		(((UpgradesMain)container.GetComponent(typeof(UpgradesMain))) as UpgradesMain).SwitchTo(currentUpgradeItem);
	}

	private IEnumerator showEffect()
	{
		return new _0024showEffect_00241210(this).GetEnumerator();
	}

	private void onDoEvent(Window window, string buttonName)
	{
		if (buttonName == "yes")
		{
			StartCoroutine(doYes());
		}
		if (buttonName == "no")
		{
			doNo();
		}
	}

	private IEnumerator doYes()
	{
		return new _0024doYes_00241215(this).GetEnumerator();
	}

	private void doNo()
	{
		if (PlayerPrefsExt.GetInt("Temp.statistic.herowindow.nomoney", 0) == 1)
		{
			Analytics.logEvent("Sales master", new Hash { { "Result", "No, after shop" } });
		}
		else
		{
			Analytics.logEvent("Sales master", new Hash { { "Result", "No, thanks" } });
		}
		PlayerPrefsExt.SetInt("Temp.statistic.herowindow.nomoney", 0);
		updateToday();
		window.doContentTween(forward: false);
		refreshValues();
		window.heroIsSomething = false;
		isSomething = false;
		shown = false;
	}

	private bool userWasToday()
	{
		int result;
		if (PlayerPrefsExt.GetInt("LoadCounter", 0) <= 2)
		{
			result = 1;
		}
		else if (PlayerPrefsExt.GetInt("Level1Completed", 0) == 0)
		{
			result = 1;
		}
		else if (PlayerPrefsExt.GetInt("Level2Completed", 0) == 0)
		{
			result = 1;
		}
		else
		{
			string text = PlayerPrefsExt.GetString("System.date", string.Empty);
			result = ((text == string.Empty) ? 1 : ((PlayerPrefsExt.GetString("System.currentDate." + containerTag, string.Empty) == text) ? 1 : 0));
		}
		return (byte)result != 0;
	}

	private void updateToday()
	{
		string text = PlayerPrefsExt.GetString("System.date", string.Empty);
		if (!(text == string.Empty))
		{
			PlayerPrefsExt.SetString("System.currentDate." + containerTag, text);
			PlayerPrefs.Save();
		}
	}
}
