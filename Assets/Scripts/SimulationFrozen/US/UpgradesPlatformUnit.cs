using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class UpgradesPlatformUnit : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024show_00242040 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal int _0024iteration_00242041;

			internal bool _0024showOnly_00242042;

			internal UpgradesPlatformUnit _0024self__00242043;

			public _0024(bool showOnly, UpgradesPlatformUnit self_)
			{
				_0024showOnly_00242042 = showOnly;
				_0024self__00242043 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00242043.button.isBought || _0024showOnly_00242042)
					{
						_0024self__00242043.obj.SetActive(value: true);
						_0024self__00242043.hided = false;
					}
					_0024iteration_00242041 = _0024self__00242043.showIteration;
					if (_0024showOnly_00242042)
					{
						_0024self__00242043.showIteration++;
						_0024self__00242043.StartCoroutine_Auto(_0024self__00242043.OnUnitShow());
						_0024self__00242043.currentShow = true;
					}
					else if (_0024self__00242043.currentShow)
					{
						_0024self__00242043.currentShow = false;
						result = (Yield(2, _0024self__00242043.StartCoroutine_Auto(_0024self__00242043.OnUnitHide())) ? 1 : 0);
						break;
					}
					goto IL_013a;
				case 2:
					if (_0024iteration_00242041 == _0024self__00242043.showIteration && !_0024self__00242043.button.isBought)
					{
						_0024self__00242043.hided = true;
						_0024self__00242043.obj.SetActive(value: false);
					}
					goto IL_013a;
				case 1:
					{
						result = 0;
						break;
					}
					IL_013a:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024showOnly_00242044;

		internal UpgradesPlatformUnit _0024self__00242045;

		public _0024show_00242040(bool showOnly, UpgradesPlatformUnit self_)
		{
			_0024showOnly_00242044 = showOnly;
			_0024self__00242045 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024showOnly_00242044, _0024self__00242045);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hide_00242046 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal UpgradesPlatformUnit _0024self__00242047;

			public _0024(UpgradesPlatformUnit self_)
			{
				_0024self__00242047 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00242047.hided)
					{
						goto case 1;
					}
					_0024self__00242047.hided = true;
					result = (Yield(2, _0024self__00242047.StartCoroutine_Auto(_0024self__00242047.OnUnitHide())) ? 1 : 0);
					break;
				case 2:
					_0024self__00242047.obj.SetActive(value: false);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UpgradesPlatformUnit _0024self__00242048;

		public _0024hide_00242046(UpgradesPlatformUnit self_)
		{
			_0024self__00242048 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00242048);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnUnitHide_00242049 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal Animation _0024a_00242050;

			internal float _0024timer_00242051;

			internal int _0024_0024788_00242052;

			internal Component[] _0024_0024789_00242053;

			internal int _0024_0024790_00242054;

			internal UpgradesPlatformUnit _0024self__00242055;

			public _0024(UpgradesPlatformUnit self_)
			{
				_0024self__00242055 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00242055.button.isBought)
					{
						goto case 1;
					}
					_0024self__00242055.animation["Work"].time = 1f;
					_0024self__00242055.animation["Work"].enabled = true;
					_0024self__00242055.animation.Sample();
					_0024self__00242055.animation["Work"].speed = -2f;
					_0024self__00242055.animation.Play("Work");
					if (_0024self__00242055.type == UnitDataBranchType.Unit)
					{
						_0024_0024788_00242052 = 0;
						_0024_0024789_00242053 = _0024self__00242055.obj.GetComponentsInChildren(typeof(Animation), includeInactive: true);
						for (_0024_0024790_00242054 = _0024_0024789_00242053.Length; _0024_0024788_00242052 < _0024_0024790_00242054; _0024_0024788_00242052++)
						{
							((Animation)_0024_0024789_00242053[_0024_0024788_00242052]).wrapMode = WrapMode.Loop;
							((Animation)_0024_0024789_00242053[_0024_0024788_00242052]).CrossFade("Idle");
						}
					}
					_0024timer_00242051 = 1f;
					goto case 2;
				case 2:
					if (_0024timer_00242051 >= 0f)
					{
						_0024timer_00242051 -= Time.deltaTime / (_0024self__00242055.animation["Work"].length / Mathf.Abs(_0024self__00242055.animation["Work"].speed));
						_0024self__00242055.obj.transform.localScale = Vector3.Lerp(Vector3.zero, Vector3.one * _0024self__00242055.scaleK, _0024timer_00242051);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024self__00242055.animation["Work"].time = 0f;
					_0024self__00242055.animation["Work"].enabled = true;
					_0024self__00242055.animation.Sample();
					_0024self__00242055.obj.transform.localScale = Vector3.zero;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UpgradesPlatformUnit _0024self__00242056;

		public _0024OnUnitHide_00242049(UpgradesPlatformUnit self_)
		{
			_0024self__00242056 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00242056);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnUnitShow_00242057 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal PlayerResources _0024cost_00242058;

			internal BuildingUnit _0024unit_00242059;

			internal TurretInfo _0024tower_00242060;

			internal UIButtonMessage _0024msg_00242061;

			internal Animation _0024a_00242062;

			internal float _0024timer_00242063;

			internal int _0024_0024792_00242064;

			internal Component[] _0024_0024793_00242065;

			internal int _0024_0024794_00242066;

			internal UpgradesPlatformUnit _0024self__00242067;

			public _0024(UpgradesPlatformUnit self_)
			{
				_0024self__00242067 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00242067.platform.main.window != null)
					{
						if (_0024self__00242067.type == UnitDataBranchType.Unit)
						{
							_0024self__00242067.platform.main.window.setIconSize(104f, 96f);
						}
						else
						{
							_0024self__00242067.platform.main.window.setIconSize(89f, 118f);
						}
						_0024self__00242067.platform.main.window.setIcon(_0024self__00242067.icon);
						_0024self__00242067.platform.main.window.setHeader(_0024self__00242067.title);
						_0024self__00242067.platform.main.window.setText(_0024self__00242067.text);
						_0024self__00242067.platform.main.upgradesSpecial.setUnit(_0024self__00242067.item);
						_0024cost_00242058 = _0024self__00242067.item.getUpgradeCost(_0024self__00242067.type, inGame: false);
						PlayerPrefsExt.SetString("Upgrades.selected.unit.uid", _0024self__00242067.item.unitDataBranch.id + "-" + _0024self__00242067.item.id);
						PlayerPrefsExt.SetString("Upgrades.selected.unit.type", _0024self__00242067.item.type.ToString());
						PlayerPrefsExt.SetInt("Upgrades.selected.unlockCost", _0024cost_00242058.gold, PlayerPrefsExt.SetType.SaveCache);
						PlayerPrefsExt.SetInt("Upgrades.selected.needLevel", _0024cost_00242058.level, PlayerPrefsExt.SetType.SaveCache);
						PlayerPrefsExt.SetInt("Upgrades.selected.attack.damage.max", _0024self__00242067.item.unitDataBranchTop.maxBranchDamage, PlayerPrefsExt.SetType.SaveCache);
						PlayerPrefsExt.SetInt("Upgrades.selected.movement.speed.max", _0024self__00242067.item.unitDataBranchTop.maxBranchSpeed, PlayerPrefsExt.SetType.SaveCache);
						PlayerPrefsExt.SetInt("Upgrades.selected.lifes.max", _0024self__00242067.item.unitDataBranchTop.maxBranchLifes, PlayerPrefsExt.SetType.SaveCache);
						PlayerPrefsExt.SetInt("Upgrades.selected.attack.range.max", _0024self__00242067.item.unitDataBranchTop.maxBranchRange, PlayerPrefsExt.SetType.SaveCache);
						if (_0024self__00242067.type == UnitDataBranchType.Unit)
						{
							_0024unit_00242059 = _0024self__00242067.item.getUnitData();
							PlayerPrefsExt.SetInt("Upgrades.selected.cost", Mathf.CeilToInt(_0024unit_00242059.cost.wood), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.cost", (int)Skills.getValueProc(1, "units.cost"), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.lifes", Mathf.CeilToInt(_0024unit_00242059.health.lifes), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.lifes", (int)Skills.getValueProc(1, "units.health.lifes"), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.damage", Mathf.CeilToInt(_0024unit_00242059.damage.from * _0024unit_00242059.damage.countInSecond), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.damage", (int)Skills.getValueProc(1, "units.damage.range"), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.speed", Mathf.CeilToInt(_0024unit_00242059.attack.speed), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.speed", (int)Skills.getValueProc(1, "units.attack.speed"), PlayerPrefsExt.SetType.SaveCache);
							if (!(_0024unit_00242059.attack.maxRange >= 12f))
							{
								PlayerPrefsExt.SetInt("Upgrades.selected.attack.range", 0, PlayerPrefsExt.SetType.SaveCache);
								PlayerPrefsExt.SetInt("Upgrades.skills.attack.range", 0, PlayerPrefsExt.SetType.SaveCache);
							}
							else
							{
								PlayerPrefsExt.SetInt("Upgrades.selected.attack.range", Mathf.CeilToInt(_0024unit_00242059.attack.maxRange), PlayerPrefsExt.SetType.SaveCache);
								PlayerPrefsExt.SetInt("Upgrades.skills.attack.range", (int)Skills.getValueProc(1, "units.attack.range"), PlayerPrefsExt.SetType.SaveCache);
							}
							PlayerPrefsExt.SetInt("Upgrades.selected.movement.speed", Mathf.CeilToInt(_0024unit_00242059.movement.speedFrom), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.movement.speed", (int)Skills.getValueProc(1, "units.movement.speed"), PlayerPrefsExt.SetType.SaveCache);
						}
						if (_0024self__00242067.type == UnitDataBranchType.Tower)
						{
							_0024tower_00242060 = _0024self__00242067.item.getTowerData();
							PlayerPrefsExt.SetInt("Upgrades.selected.cost", Mathf.CeilToInt(_0024tower_00242060.cost.wood), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.cost", (int)Skills.getValueProc(1, "towers.cost"), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.lifes", Mathf.CeilToInt(_0024tower_00242060.health.lifes), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.lifes", (int)Skills.getValueProc(1, "towers.health.lifes"), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.damage", Mathf.CeilToInt(_0024tower_00242060.damage.from * _0024tower_00242060.damage.countInSecond), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.damage", (int)Skills.getValueProc(1, "towers.damage.range"), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.speed", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.speed", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.range", Mathf.CeilToInt(_0024tower_00242060.attack.maxRange), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.range", (int)Skills.getValueProc(1, "towers.attack.range"), PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.critChance", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.critChance", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.critDamage", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.critDamage", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.splashChance", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.splashChance", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.attack.splashDamage", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.attack.splashDamage", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.selected.movement.speed", 0, PlayerPrefsExt.SetType.SaveCache);
							PlayerPrefsExt.SetInt("Upgrades.skills.movement.speed", 0, PlayerPrefsExt.SetType.SaveCache);
						}
						_0024self__00242067.platform.main.window.mainButton.gameObject.SetActive(value: true);
						_0024self__00242067.platform.main.window.cancelButton.gameObject.SetActive(value: false);
						_0024msg_00242061 = _0024self__00242067.platform.main.window.mainButton.GetComponentsInChildren(typeof(UIButtonMessage), includeInactive: true)[0] as UIButtonMessage;
						if (_0024msg_00242061 != null)
						{
							_0024msg_00242061.target = _0024self__00242067.gameObject;
						}
						_0024self__00242067.platform.main.window.show();
						_0024self__00242067.platform.main.upgradesSpecial.onWindowShow();
						GlobalEvents.OnSetKey();
					}
					if (_0024self__00242067.button.isBought)
					{
						goto case 1;
					}
					_0024self__00242067.animation["Work"].time = 0f;
					_0024self__00242067.animation["Work"].enabled = true;
					_0024self__00242067.animation.Sample();
					_0024self__00242067.animation["Work"].speed = 1f;
					_0024self__00242067.animation.Play("Work");
					if (_0024self__00242067.type == UnitDataBranchType.Unit)
					{
						_0024_0024792_00242064 = 0;
						_0024_0024793_00242065 = _0024self__00242067.obj.GetComponentsInChildren(typeof(Animation), includeInactive: true);
						for (_0024_0024794_00242066 = _0024_0024793_00242065.Length; _0024_0024792_00242064 < _0024_0024794_00242066; _0024_0024792_00242064++)
						{
							((Animation)_0024_0024793_00242065[_0024_0024792_00242064]).wrapMode = WrapMode.Loop;
							((Animation)_0024_0024793_00242065[_0024_0024792_00242064]).CrossFade("Idle");
						}
					}
					_0024timer_00242063 = 0f;
					goto case 2;
				case 2:
					if (_0024timer_00242063 <= 1f)
					{
						_0024timer_00242063 += Time.deltaTime / _0024self__00242067.animation["Work"].length;
						_0024self__00242067.obj.transform.localScale = Vector3.Lerp(Vector3.zero, Vector3.one * _0024self__00242067.scaleK, _0024timer_00242063);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UpgradesPlatformUnit _0024self__00242068;

		public _0024OnUnitShow_00242057(UpgradesPlatformUnit self_)
		{
			_0024self__00242068 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00242068);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnShow_00242069 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal PlayerResources _0024cost_00242070;

			internal Animation _0024a_00242071;

			internal int _0024_0024796_00242072;

			internal Component[] _0024_0024797_00242073;

			internal int _0024_0024798_00242074;

			internal UpgradesPlatformUnit _0024self__00242075;

			public _0024(UpgradesPlatformUnit self_)
			{
				_0024self__00242075 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00242075.item == null)
					{
						goto case 1;
					}
					_0024cost_00242070 = _0024self__00242075.item.getUpgradeCost(_0024self__00242075.type, inGame: false);
					_0024self__00242075.button.setCost(_0024cost_00242070);
					_0024self__00242075.button.setIcon(_0024self__00242075.icon);
					if (_0024self__00242075.item.isEnabledNode(_0024self__00242075.type))
					{
						_0024self__00242075.button.disabled = false;
						if (_0024self__00242075.item.isBought(_0024self__00242075.type))
						{
							goto case 2;
						}
						_0024self__00242075.button.isBought = false;
						if (_0024self__00242075.canBuy(_0024self__00242075.item, _0024self__00242075.type))
						{
							_0024self__00242075.button.canBuy = true;
						}
						else
						{
							_0024self__00242075.button.canBuy = false;
						}
						if (_0024cost_00242070.level <= PlayerInfo.resources.level)
						{
							_0024self__00242075.button.levelLock = false;
						}
						else
						{
							_0024self__00242075.button.levelLock = true;
						}
					}
					else
					{
						_0024self__00242075.button.disabled = true;
					}
					goto IL_02f4;
				case 2:
					if (_0024self__00242075.hided)
					{
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					if (_0024self__00242075.type == UnitDataBranchType.Unit)
					{
						_0024_0024796_00242072 = 0;
						_0024_0024797_00242073 = _0024self__00242075.obj.GetComponentsInChildren(typeof(Animation), includeInactive: true);
						for (_0024_0024798_00242074 = _0024_0024797_00242073.Length; _0024_0024796_00242072 < _0024_0024798_00242074; _0024_0024796_00242072++)
						{
							((Animation)_0024_0024797_00242073[_0024_0024796_00242072]).wrapMode = WrapMode.Loop;
							((Animation)_0024_0024797_00242073[_0024_0024796_00242072]).cullingType = AnimationCullingType.BasedOnRenderers;
							((Animation)_0024_0024797_00242073[_0024_0024796_00242072]).CrossFade("Idle");
						}
					}
					_0024self__00242075.animation["Work"].time = 1f;
					_0024self__00242075.animation["Work"].enabled = true;
					_0024self__00242075.animation.Sample();
					_0024self__00242075.obj.transform.localScale = Vector3.one * _0024self__00242075.scaleK;
					_0024self__00242075.button.isBought = true;
					goto IL_02f4;
				case 1:
					{
						result = 0;
						break;
					}
					IL_02f4:
					_0024self__00242075.button.apply();
					if (_0024self__00242075.button.isBought)
					{
						_0024self__00242075.hided = false;
					}
					else
					{
						_0024self__00242075.hided = true;
					}
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal UpgradesPlatformUnit _0024self__00242076;

		public _0024OnShow_00242069(UpgradesPlatformUnit self_)
		{
			_0024self__00242076 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00242076);
		}
	}

	public Transform spawnPoint;

	public AnimationClip clip;

	public UnitDataBranchType type;

	private GameObject buttonObj;

	private UpgradesPlatformButton button;

	public UnitDataBranchItem item;

	public int index;

	private GameObject obj;

	private float scaleK;

	public UpgradesPlatform platform;

	public Vector3 camPosition;

	public Quaternion camRotation;

	private bool hided;

	private bool currentShow;

	private string icon;

	private string title;

	private string text;

	private ParticleSystem particleBuy;

	private int showIteration;

	public UpgradesPlatformUnit()
	{
		hided = true;
	}

	public virtual void hideUnit()
	{
	}

	public virtual void showUnit()
	{
	}

	private void createUnit()
	{
		string path = string.Empty;
		if (type == UnitDataBranchType.Unit)
		{
			scaleK = 2.5f;
			BuildingUnit unitData = item.getUnitData();
			path = unitData.prefabPath;
			icon = unitData.icon();
		}
		if (type == UnitDataBranchType.Tower)
		{
			scaleK = 1f;
			TurretInfo towerData = item.getTowerData();
			path = towerData.prefabPath;
			icon = towerData.icon();
		}
		obj = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load(path) as GameObject)) as GameObject;
		button = ((UpgradesPlatformButton)buttonObj.GetComponent(typeof(UpgradesPlatformButton))) as UpgradesPlatformButton;
		button.platformUnit = this;
		button.init(obj);
		obj.transform.parent = spawnPoint;
		obj.transform.localPosition = Vector3.zero;
		if (type == UnitDataBranchType.Unit)
		{
			obj.transform.localEulerAngles = new Vector3(0f, -90f, 0f);
		}
		if (type == UnitDataBranchType.Tower)
		{
			obj.transform.localEulerAngles = new Vector3(0f, 180f, 0f);
		}
		obj.transform.localScale = Vector3.zero;
		if (type == UnitDataBranchType.Tower)
		{
			UIRoot uIRoot = ((UIRoot)obj.GetComponent(typeof(UIRoot))) as UIRoot;
			if (uIRoot != null)
			{
				UnityEngine.Object.DestroyImmediate(uIRoot);
			}
		}
		int i = 0;
		Component[] componentsInChildren = obj.GetComponentsInChildren(typeof(ParticleSystem), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((ParticleSystem)componentsInChildren[i]).active = false;
		}
		UnitMain unitMain = ((UnitMain)obj.GetComponent(typeof(UnitMain))) as UnitMain;
		if (unitMain != null)
		{
			unitMain.setupMaterial(1, bump: true);
			if (unitMain.bar != null)
			{
				UnityEngine.Object.Destroy(unitMain.bar.gameObject);
			}
			UnityEngine.Object.Destroy(unitMain);
		}
		BuildingMain buildingMain = ((BuildingMain)obj.GetComponent(typeof(BuildingMain))) as BuildingMain;
		if (buildingMain != null)
		{
			UnityEngine.Object.Destroy(buildingMain);
		}
		updateStates();
	}

	public virtual void init(UnitDataBranchItem item, int index, UnitDataBranchType type)
	{
		this.index = index;
		this.type = type;
		this.item = item;
		title = item.title;
		text = item.text;
		buttonObj = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Upgrades/Button") as GameObject)) as GameObject;
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Upgrades/BuyEffect") as GameObject)) as GameObject;
		gameObject.transform.parent = spawnPoint;
		gameObject.transform.localScale = Vector3.one;
		gameObject.transform.localPosition = Vector3.zero;
		particleBuy = gameObject.particleSystem;
		(((CameraBillboard)buttonObj.GetComponent(typeof(CameraBillboard))) as CameraBillboard).camTr = platform.main.camObj;
		buttonObj.transform.parent = spawnPoint;
		buttonObj.transform.localScale = new Vector3(0.2f, 0.2f, 0.2f);
		buttonObj.transform.localPosition = new Vector3(0f, 20f, 0f);
		if (this.type == UnitDataBranchType.Unit && this.item.id == 1 && this.item.unitDataBranch.id == 0)
		{
			buttonObj.tag = "MenuTutorialBuyUnit1";
		}
		GameObject gameObject2 = new GameObject("CamPosition");
		gameObject2.transform.parent = transform;
		if (this.type == UnitDataBranchType.Unit)
		{
			gameObject2.transform.localPosition = new Vector3(-50f, 10f, -18f);
		}
		if (this.type == UnitDataBranchType.Tower)
		{
			gameObject2.transform.localPosition = new Vector3(15f, 0f, -60f);
		}
		camPosition = gameObject2.transform.position;
		camRotation = Quaternion.Euler(330f, 0f, 0f);
		UnityEngine.Object.Destroy(gameObject2);
		createUnit();
	}

	private bool canBuy(UnitDataBranchItem uItem, UnitDataBranchType type)
	{
		return PlayerInfo.resources.canSpent(uItem.getUpgradeCost(type, inGame: false), checkOnlyLevel: true);
	}

	public virtual void ShowItem(Vector3 pos, Quaternion rot)
	{
		if (!platform.main.switchInProgress && platform.main.gameObject.activeInHierarchy && platform.main.gameObject.activeSelf)
		{
			platform.main.switchCamera(pos, rot, this);
		}
	}

	public virtual IEnumerator show(bool showOnly)
	{
		return new _0024show_00242040(showOnly, this).GetEnumerator();
	}

	public virtual IEnumerator hide()
	{
		return new _0024hide_00242046(this).GetEnumerator();
	}

	public virtual void BuyUnit(GameObject castObject)
	{
		PlayerResources upgradeCost = item.getUpgradeCost(type, inGame: false);
		if (!PlayerInfo.resources.canSpent(upgradeCost))
		{
			PlayerPrefsExt.SetString("Temp.shop.name", "UnitUpgrade");
			ShopMain.NoMoney(upgradeCost, new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(updateStates)));
		}
		else if (!button.isBought && button.canBuy && !button.levelLock)
		{
			BuyUnitDo(upgradeCost);
		}
	}

	public static void onRegisterUser(MEService.WWW.ResponseState state, User user)
	{
		if (GlobalUnitList.unitDataConfig != null)
		{
			string[] allKeys = GlobalUnitList.unitDataConfig.getAllKeys();
			for (int i = 0; i < allKeys.Length; i++)
			{
				Debug.Log(allKeys[i] + "," + Service.user.properties.getValue(allKeys[i]));
				PlayerPrefsExt.SetInt(allKeys[i], (int)Service.user.properties.getValue(allKeys[i]), PlayerPrefsExt.SetType.SaveCache);
			}
		}
		PlayerInfo.resources.gold = (int)Service.user.properties.getValue("ResourcesGold");
		PlayerInfo.resources.update();
		GlobalEvents.OnSetKey();
	}

	public static bool BuyUnitDo(UnitDataBranchItem item, PlayerResources cost)
	{
		int result;
		if (!PlayerInfo.resources.canSpent(cost))
		{
			result = 0;
		}
		else
		{
			Service.user.properties.subValue("ResourcesGold", cost.gold);
			PlayerInfo.resources.spent(cost);
			if (item.buyUpgrade(item.type))
			{
				Service.RegisterUser(onRegisterUser);
				PlayerInfo.resources.update();
				GlobalEvents.OnUnitMenuUnlock();
				Statistic.addValue(-1, "nutsSpent", cost.gold);
				GlobalEvents.OnSetKey();
				result = 1;
			}
			else
			{
				result = 0;
			}
		}
		return (byte)result != 0;
	}

	public virtual void BuyUnitDo(PlayerResources cost)
	{
		if (BuyUnitDo(item, cost))
		{
			platform.main.window.mainButton.gameObject.SetActive(value: false);
			platform.main.window.cancelButton.gameObject.SetActive(value: true);
			button.isBought = true;
			particleBuy.Emit(100);
			particleBuy.Play();
			platform.main.currentSelectedIndex = index;
		}
	}

	public virtual IEnumerator OnUnitHide()
	{
		return new _0024OnUnitHide_00242049(this).GetEnumerator();
	}

	public virtual IEnumerator OnUnitShow()
	{
		return new _0024OnUnitShow_00242057(this).GetEnumerator();
	}

	public virtual void updateStates()
	{
		if (item == null)
		{
			return;
		}
		PlayerResources upgradeCost = item.getUpgradeCost(type, inGame: false);
		button.setCost(upgradeCost);
		button.setIcon(icon);
		if (item.isEnabledNode(type))
		{
			button.disabled = false;
			if (item.isBought(type))
			{
				button.isBought = true;
			}
			else
			{
				button.isBought = false;
				if (canBuy(item, type))
				{
					button.canBuy = true;
				}
				else
				{
					button.canBuy = false;
				}
				if (upgradeCost.level <= PlayerInfo.resources.level)
				{
					button.levelLock = false;
				}
				else
				{
					button.levelLock = true;
				}
			}
		}
		else
		{
			button.disabled = true;
		}
		button.apply();
		if (button.isBought)
		{
			hided = false;
		}
		else
		{
			hided = true;
		}
	}

	public virtual IEnumerator OnShow()
	{
		return new _0024OnShow_00242069(this).GetEnumerator();
	}
}
