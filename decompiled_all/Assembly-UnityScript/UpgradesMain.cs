using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class UpgradesMain : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnShow_00241977 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal bool _0024heroShow_00241978;

			internal HeroWindow _0024heroWindow_00241979;

			internal UpgradesMain _0024self__00241980;

			public _0024(bool heroShow, HeroWindow heroWindow, UpgradesMain self_)
			{
				_0024heroShow_00241978 = heroShow;
				_0024heroWindow_00241979 = heroWindow;
				_0024self__00241980 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241980.camMainObj.cullingMask = _0024self__00241980.camMainLayers;
					_0024self__00241980.camUIObj.cullingMask = _0024self__00241980.uiMask;
					_0024self__00241980.camFXObj.cullingMask = _0024self__00241980.camFXLayers;
					RenderSettings.fog = true;
					_0024self__00241980.init();
					if (_0024heroShow_00241978)
					{
						goto case 2;
					}
					goto IL_00b5;
				case 2:
					if (!_0024heroWindow_00241979.inited)
					{
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto IL_00b5;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00b5:
					if (_0024heroShow_00241978 && _0024heroWindow_00241979.isSomething)
					{
						_0024self__00241980.currentHero = _0024heroWindow_00241979;
						if (_0024self__00241980.currentSelectedType == 0)
						{
							_0024self__00241980.StartCoroutine_Auto(_0024self__00241980.unitsItem.show(imm: true));
							_0024self__00241980.StartCoroutine_Auto(_0024self__00241980.towersItem.hide(imm: true));
							_0024self__00241980.StartCoroutine_Auto(_0024self__00241980.unitsItem.OnBranchSelect(_0024self__00241980.currentSelectedIndex, _0024self__00241980.currentSelectedBranch, imm: true));
							if (_0024self__00241980.currentSelectedUnit != null)
							{
								_0024self__00241980.switchCamera(_0024self__00241980.currentSelectedUnit.camPosition, _0024self__00241980.currentSelectedUnit.camRotation, _0024self__00241980.currentSelectedUnit);
							}
						}
						if (_0024self__00241980.currentSelectedType == 1)
						{
							_0024self__00241980.StartCoroutine_Auto(_0024self__00241980.unitsItem.hide(imm: true));
							_0024self__00241980.StartCoroutine_Auto(_0024self__00241980.towersItem.show(imm: true));
							_0024self__00241980.StartCoroutine_Auto(_0024self__00241980.towersItem.OnBranchSelect(_0024self__00241980.currentSelectedIndex, _0024self__00241980.currentSelectedBranch, imm: true));
							if (_0024self__00241980.currentSelectedUnit != null)
							{
								_0024self__00241980.switchCamera(_0024self__00241980.currentSelectedUnit.camPosition, _0024self__00241980.currentSelectedUnit.camRotation, _0024self__00241980.currentSelectedUnit);
							}
						}
					}
					else
					{
						_0024self__00241980.Reset();
					}
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024heroShow_00241981;

		internal HeroWindow _0024heroWindow_00241982;

		internal UpgradesMain _0024self__00241983;

		public _0024OnShow_00241977(bool heroShow, HeroWindow heroWindow, UpgradesMain self_)
		{
			_0024heroShow_00241981 = heroShow;
			_0024heroWindow_00241982 = heroWindow;
			_0024self__00241983 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024heroShow_00241981, _0024heroWindow_00241982, _0024self__00241983);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnHide_00241984 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal ICallable _0024callback_00241985;

			internal UpgradesMain _0024self__00241986;

			public _0024(ICallable callback, UpgradesMain self_)
			{
				_0024callback_00241985 = callback;
				_0024self__00241986 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					MainLoader.setLoadPrefs();
					if (_0024self__00241986.window != null)
					{
						_0024self__00241986.window.hide();
						_0024self__00241986.unitsItem.slideOnStop();
						_0024self__00241986.towersItem.slideOnStop();
					}
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					if (_0024self__00241986.window != null)
					{
						RenderSettings.fog = false;
						_0024self__00241986.camMainObj.cullingMask = 0;
						_0024self__00241986.camUIObj.cullingMask = 0;
						_0024self__00241986.camFXObj.cullingMask = 0;
						_0024self__00241986.upgradesSpecial.OnHide();
						_0024self__00241986.window.destroy();
					}
					if (!RuntimeServices.EqualityOperator(_0024callback_00241985, null))
					{
						_0024callback_00241985.Call(new object[0]);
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

		internal ICallable _0024callback_00241987;

		internal UpgradesMain _0024self__00241988;

		public _0024OnHide_00241984(ICallable callback, UpgradesMain self_)
		{
			_0024callback_00241987 = callback;
			_0024self__00241988 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024callback_00241987, _0024self__00241988);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024RollUpMenuUnits_00241989 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal UpgradesMain _0024self__00241990;

			public _0024(UpgradesMain self_)
			{
				_0024self__00241990 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241990.StartCoroutine_Auto(_0024self__00241990.towersItem.hide(imm: false))) ? 1 : 0);
					break;
				case 2:
					result = (Yield(3, _0024self__00241990.StartCoroutine_Auto(_0024self__00241990.unitsItem.show(imm: false))) ? 1 : 0);
					break;
				case 3:
					if (_0024self__00241990.currentSelectedType == 0)
					{
						_0024self__00241990.StartCoroutine_Auto(_0024self__00241990.unitsItem.OnBranchSelect(_0024self__00241990.currentSelectedIndex, _0024self__00241990.currentSelectedBranch, imm: false));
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

		internal UpgradesMain _0024self__00241991;

		public _0024RollUpMenuUnits_00241989(UpgradesMain self_)
		{
			_0024self__00241991 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241991);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024RollUpMenuTowers_00241992 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal UpgradesMain _0024self__00241993;

			public _0024(UpgradesMain self_)
			{
				_0024self__00241993 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241993.StartCoroutine_Auto(_0024self__00241993.unitsItem.hide(imm: false))) ? 1 : 0);
					break;
				case 2:
					result = (Yield(3, _0024self__00241993.StartCoroutine_Auto(_0024self__00241993.towersItem.show(imm: false))) ? 1 : 0);
					break;
				case 3:
					if (_0024self__00241993.currentSelectedType == 1)
					{
						_0024self__00241993.StartCoroutine_Auto(_0024self__00241993.towersItem.OnBranchSelect(_0024self__00241993.currentSelectedIndex, _0024self__00241993.currentSelectedBranch, imm: false));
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

		internal UpgradesMain _0024self__00241994;

		public _0024RollUpMenuTowers_00241992(UpgradesMain self_)
		{
			_0024self__00241994 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241994);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_OnUnitBranchSelect_00241995 : GenericGenerator<YieldInstruction>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<YieldInstruction>, IEnumerator
		{
			internal GameObject _0024castObject_00241996;

			internal UpgradesMain _0024self__00241997;

			public _0024(GameObject castObject, UpgradesMain self_)
			{
				_0024castObject_00241996 = castObject;
				_0024self__00241997 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241997.selectInProgress)
					{
						goto case 1;
					}
					_0024self__00241997.selectInProgress = true;
					_0024self__00241997.currentSelectedType = 0;
					_0024self__00241997.currentSelectedIndex = (((StorageInt)_0024castObject_00241996.transform.parent.GetComponent(typeof(StorageInt))) as StorageInt).value;
					_0024self__00241997.currentSelectedBranch = (((StorageInt)_0024castObject_00241996.GetComponent(typeof(StorageInt))) as StorageInt).value;
					result = (Yield(2, _0024self__00241997.StartCoroutine_Auto(_0024self__00241997.branchSelect(_0024self__00241997.currentSelectedType, _0024self__00241997.currentSelectedIndex, _0024self__00241997.currentSelectedBranch))) ? 1 : 0);
					break;
				case 2:
					result = (Yield(3, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 3:
					_0024self__00241997.selectInProgress = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024castObject_00241998;

		internal UpgradesMain _0024self__00241999;

		public _0024_OnUnitBranchSelect_00241995(GameObject castObject, UpgradesMain self_)
		{
			_0024castObject_00241998 = castObject;
			_0024self__00241999 = self_;
		}

		public override IEnumerator<YieldInstruction> GetEnumerator()
		{
			return new _0024(_0024castObject_00241998, _0024self__00241999);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_OnTowerBranchSelect_00242000 : GenericGenerator<YieldInstruction>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<YieldInstruction>, IEnumerator
		{
			internal GameObject _0024castObject_00242001;

			internal UpgradesMain _0024self__00242002;

			public _0024(GameObject castObject, UpgradesMain self_)
			{
				_0024castObject_00242001 = castObject;
				_0024self__00242002 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00242002.selectInProgress)
					{
						goto case 1;
					}
					_0024self__00242002.selectInProgress = true;
					_0024self__00242002.currentSelectedType = 1;
					_0024self__00242002.currentSelectedIndex = (((StorageInt)_0024castObject_00242001.transform.parent.GetComponent(typeof(StorageInt))) as StorageInt).value;
					_0024self__00242002.currentSelectedBranch = (((StorageInt)_0024castObject_00242001.GetComponent(typeof(StorageInt))) as StorageInt).value;
					result = (Yield(2, _0024self__00242002.StartCoroutine_Auto(_0024self__00242002.branchSelect(_0024self__00242002.currentSelectedType, _0024self__00242002.currentSelectedIndex, _0024self__00242002.currentSelectedBranch))) ? 1 : 0);
					break;
				case 2:
					result = (Yield(3, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 3:
					_0024self__00242002.selectInProgress = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024castObject_00242003;

		internal UpgradesMain _0024self__00242004;

		public _0024_OnTowerBranchSelect_00242000(GameObject castObject, UpgradesMain self_)
		{
			_0024castObject_00242003 = castObject;
			_0024self__00242004 = self_;
		}

		public override IEnumerator<YieldInstruction> GetEnumerator()
		{
			return new _0024(_0024castObject_00242003, _0024self__00242004);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024branchSelect_00242005 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal int _0024type_00242006;

			internal int _0024index_00242007;

			internal int _0024branch_00242008;

			internal UpgradesMain _0024self__00242009;

			public _0024(int type, int index, int branch, UpgradesMain self_)
			{
				_0024type_00242006 = type;
				_0024index_00242007 = index;
				_0024branch_00242008 = branch;
				_0024self__00242009 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024type_00242006 == 0)
					{
						result = (Yield(2, _0024self__00242009.StartCoroutine_Auto(_0024self__00242009.unitsItem.OnBranchSelect(_0024index_00242007, _0024branch_00242008, imm: false))) ? 1 : 0);
						break;
					}
					goto case 2;
				case 2:
					if (_0024type_00242006 == 1)
					{
						result = (Yield(3, _0024self__00242009.StartCoroutine_Auto(_0024self__00242009.towersItem.OnBranchSelect(_0024index_00242007, _0024branch_00242008, imm: false))) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024type_00242010;

		internal int _0024index_00242011;

		internal int _0024branch_00242012;

		internal UpgradesMain _0024self__00242013;

		public _0024branchSelect_00242005(int type, int index, int branch, UpgradesMain self_)
		{
			_0024type_00242010 = type;
			_0024index_00242011 = index;
			_0024branch_00242012 = branch;
			_0024self__00242013 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024type_00242010, _0024index_00242011, _0024branch_00242012, _0024self__00242013);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024switchCamera_00242014 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00242015;

			internal Vector3 _0024pos_00242016;

			internal Quaternion _0024rot_00242017;

			internal UpgradesPlatformUnit _0024showOnly_00242018;

			internal bool _0024imm_00242019;

			internal UpgradesMain _0024self__00242020;

			public _0024(Vector3 pos, Quaternion rot, UpgradesPlatformUnit showOnly, bool imm, UpgradesMain self_)
			{
				_0024pos_00242016 = pos;
				_0024rot_00242017 = rot;
				_0024showOnly_00242018 = showOnly;
				_0024imm_00242019 = imm;
				_0024self__00242020 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if ((_0024showOnly_00242018 != null && _0024self__00242020.inUnit) || _0024self__00242020.switchInProgress)
					{
						goto case 1;
					}
					_0024self__00242020.switchInProgress = true;
					if (_0024self__00242020.window == null)
					{
						_0024self__00242020.window = Windows.createWindow(Windows.Type.UpgradesUnit, new object[0]);
						_0024self__00242020.upgradesSpecial = ((UpgradesSpecial)_0024self__00242020.window.GetComponent(typeof(UpgradesSpecial))) as UpgradesSpecial;
						_0024self__00242020.upgradesSpecial.main = _0024self__00242020;
					}
					else
					{
						_0024self__00242020.window.hide();
					}
					if (_0024self__00242020.currentHero != null && _0024self__00242020.currentHero.shown)
					{
						_0024self__00242020.upgradesSpecial.lockBack.SetActive(value: false);
						_0024self__00242020.upgradesSpecial.back.enabled = false;
					}
					else
					{
						_0024self__00242020.upgradesSpecial.lockBack.SetActive(value: true);
						_0024self__00242020.upgradesSpecial.back.enabled = true;
					}
					if (_0024showOnly_00242018 != null)
					{
						_0024self__00242020.inUnit = true;
						_0024self__00242020.camUIObj.cullingMask = 0;
						if (_0024self__00242020.currentPlatform != null)
						{
							_0024self__00242020.currentPlatform.showOnly(_0024showOnly_00242018);
						}
					}
					else
					{
						_0024self__00242020.inUnit = false;
						_0024self__00242020.camUIObj.cullingMask = _0024self__00242020.uiMask;
						_0024self__00242020.currentPlatform.showAll();
					}
					_0024self__00242020.newPosition = _0024pos_00242016;
					_0024self__00242020.newRotation = _0024rot_00242017;
					if (!_0024imm_00242019)
					{
						_0024timer_00242015 = 0f;
						goto case 2;
					}
					_0024self__00242020.cam.position = _0024self__00242020.newPosition;
					_0024self__00242020.cam.rotation = _0024self__00242020.newRotation;
					goto IL_0326;
				case 2:
					if (_0024timer_00242015 <= 1f)
					{
						_0024timer_00242015 += Time.deltaTime / _0024self__00242020.camSpeed;
						_0024self__00242020.cam.position = Vector3.Lerp(_0024self__00242020.currentPosition, _0024self__00242020.newPosition, _0024timer_00242015);
						_0024self__00242020.cam.rotation = Quaternion.Lerp(_0024self__00242020.currentRotation, _0024self__00242020.newRotation, _0024timer_00242015);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto IL_0326;
				case 3:
					if (_0024self__00242020.currentHero.shown)
					{
						result = (YieldDefault(3) ? 1 : 0);
						break;
					}
					_0024self__00242020.upgradesSpecial.lockBack.SetActive(value: true);
					_0024self__00242020.upgradesSpecial.back.enabled = true;
					goto IL_03dd;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0326:
					_0024self__00242020.currentPosition = _0024self__00242020.newPosition;
					_0024self__00242020.currentRotation = _0024self__00242020.newRotation;
					_0024self__00242020.switchInProgress = false;
					if (_0024self__00242020.currentHero != null && _0024self__00242020.currentHero.shown)
					{
						goto case 3;
					}
					goto IL_03dd;
					IL_03dd:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal Vector3 _0024pos_00242021;

		internal Quaternion _0024rot_00242022;

		internal UpgradesPlatformUnit _0024showOnly_00242023;

		internal bool _0024imm_00242024;

		internal UpgradesMain _0024self__00242025;

		public _0024switchCamera_00242014(Vector3 pos, Quaternion rot, UpgradesPlatformUnit showOnly, bool imm, UpgradesMain self_)
		{
			_0024pos_00242021 = pos;
			_0024rot_00242022 = rot;
			_0024showOnly_00242023 = showOnly;
			_0024imm_00242024 = imm;
			_0024self__00242025 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024pos_00242021, _0024rot_00242022, _0024showOnly_00242023, _0024imm_00242024, _0024self__00242025);
		}
	}

	public Transform main3d;

	public Transform cam;

	public Transform camObj;

	public float camSpeed;

	public AntialiasingAsPostEffect antialiasing;

	public Camera camMainObj;

	public LayerMask camMainLayers;

	public Camera camUIObj;

	public LayerMask uiMask;

	public Camera camFXObj;

	public LayerMask camFXLayers;

	public UpgradesItem unitsItem;

	public UITable unitsTable;

	public Transform unitsBack;

	public UpgradesItem towersItem;

	public UITable towersTable;

	public Transform towersBack;

	private int currentSelectedType;

	public int currentSelectedIndex;

	private int currentSelectedBranch;

	private UpgradesPlatformUnit currentSelectedUnit;

	private bool inited;

	private int currentSelectedBranchDefault;

	private Vector3 currentPosition;

	private Vector3 newPosition;

	private Quaternion currentRotation;

	private Quaternion newRotation;

	public bool switchInProgress;

	public UpgradesSpecial upgradesSpecial;

	public UpgradesPlatform currentPlatform;

	public Window window;

	public HeroWindow currentHero;

	private bool inUnit;

	private bool selectInProgress;

	public UpgradesMain()
	{
		camSpeed = 0.5f;
		currentPosition = Vector3.zero;
		currentRotation = Quaternion.identity;
	}

	public virtual void OnEnable()
	{
		if (PlayerPrefsExt.GetInt("Level3Completed", 0) == 1)
		{
			FingerGestures.OnSwipe += OnSwipe;
		}
		GlobalEventsExt.OnLoadMenuAfterLast += OnLoadMenuAfterLast;
	}

	public virtual void OnDisable()
	{
		if (PlayerPrefsExt.GetInt("Level3Completed", 0) == 1)
		{
			FingerGestures.OnSwipe -= OnSwipe;
		}
		GlobalEventsExt.OnLoadMenuAfterLast -= OnLoadMenuAfterLast;
	}

	public virtual void Awake()
	{
		GlobalUnitList.generateList(UnitDataBranchType.Unit);
		GlobalUnitList.generateList(UnitDataBranchType.Tower);
	}

	public virtual void Reset()
	{
		StartCoroutine_Auto(unitsItem.show(imm: true));
		StartCoroutine_Auto(towersItem.hide(imm: true));
		currentSelectedType = 0;
		currentSelectedIndex = 0;
		currentSelectedBranch = 0;
		StartCoroutine_Auto(unitsItem.OnBranchSelect(0, 0, imm: true));
	}

	public virtual void OnLoadMenuAfterLast()
	{
		initYield();
	}

	private void initYield()
	{
		init();
	}

	public virtual void OnSwipe(Vector2 startPos, FingerGestures.SwipeDirection direction, float velocity)
	{
		if (!App.inGame && !inUnit)
		{
			if (direction == FingerGestures.SwipeDirection.Left)
			{
				branchSelectNext();
			}
			if (direction == FingerGestures.SwipeDirection.Right)
			{
				branchSelectPrev();
			}
		}
	}

	public virtual void UnlockCurrentUnit(PlayerResources cost)
	{
		if (currentSelectedUnit != null)
		{
			currentSelectedUnit.BuyUnitDo(cost);
		}
	}

	public virtual IEnumerator OnShow(bool heroShow, HeroWindow heroWindow)
	{
		return new _0024OnShow_00241977(heroShow, heroWindow, this).GetEnumerator();
	}

	public virtual IEnumerator OnHide(ICallable callback)
	{
		return new _0024OnHide_00241984(callback, this).GetEnumerator();
	}

	public virtual IEnumerator RollUpMenuUnits()
	{
		return new _0024RollUpMenuUnits_00241989(this).GetEnumerator();
	}

	public virtual IEnumerator RollUpMenuTowers()
	{
		return new _0024RollUpMenuTowers_00241992(this).GetEnumerator();
	}

	public virtual void ShowCurrentBranch()
	{
		if (currentSelectedType == 0)
		{
			StartCoroutine_Auto(unitsItem.OnBranchSelect(currentSelectedIndex, currentSelectedBranch, imm: false));
		}
		if (currentSelectedType == 1)
		{
			StartCoroutine_Auto(towersItem.OnBranchSelect(currentSelectedIndex, currentSelectedBranch, imm: false));
		}
	}

	public virtual void OnUnitBranchSelect(GameObject castObject)
	{
		StartCoroutine(_OnUnitBranchSelect(castObject));
	}

	private IEnumerator _OnUnitBranchSelect(GameObject castObject)
	{
		return new _0024_OnUnitBranchSelect_00241995(castObject, this).GetEnumerator();
	}

	public virtual void OnTowerBranchSelect(GameObject castObject)
	{
		StartCoroutine(_OnTowerBranchSelect(castObject));
	}

	private IEnumerator _OnTowerBranchSelect(GameObject castObject)
	{
		return new _0024_OnTowerBranchSelect_00242000(castObject, this).GetEnumerator();
	}

	public virtual IEnumerator branchSelect(int type, int index, int branch)
	{
		return new _0024branchSelect_00242005(type, index, branch, this).GetEnumerator();
	}

	public virtual void branchSelectNext()
	{
		UpgradesPlatform upgradesPlatform = null;
		int index = currentSelectedIndex;
		if (currentSelectedType == 0)
		{
			upgradesPlatform = unitsItem.getNextItem(index);
		}
		if (currentSelectedType == 1)
		{
			upgradesPlatform = towersItem.getNextItem(index);
		}
		currentSelectedIndex = upgradesPlatform.index;
		currentSelectedBranch = upgradesPlatform.branch;
		StartCoroutine_Auto(branchSelect(currentSelectedType, upgradesPlatform.index, upgradesPlatform.branch));
	}

	public virtual void branchSelectPrev()
	{
		UpgradesPlatform upgradesPlatform = null;
		int index = currentSelectedIndex;
		if (currentSelectedType == 0)
		{
			upgradesPlatform = unitsItem.getPrevItem(index);
		}
		if (currentSelectedType == 1)
		{
			upgradesPlatform = towersItem.getPrevItem(index);
		}
		currentSelectedIndex = upgradesPlatform.index;
		currentSelectedBranch = upgradesPlatform.branch;
		StartCoroutine_Auto(branchSelect(currentSelectedType, upgradesPlatform.index, upgradesPlatform.branch));
	}

	public virtual void SwitchTo(UnitDataBranchItem item)
	{
		fillInList(item);
	}

	public virtual void switchCamera(Vector3 pos)
	{
		StartCoroutine_Auto(switchCamera(pos, Quaternion.identity, null, imm: false));
	}

	public virtual void switchCamera(Vector3 pos, bool imm)
	{
		StartCoroutine_Auto(switchCamera(pos, Quaternion.identity, null, imm));
	}

	public virtual void switchCamera(Vector3 pos, Quaternion rot, UpgradesPlatformUnit showOnly)
	{
		StartCoroutine_Auto(switchCamera(pos, rot, showOnly, imm: false));
	}

	public virtual IEnumerator switchCamera(Vector3 pos, Quaternion rot, UpgradesPlatformUnit showOnly, bool imm)
	{
		return new _0024switchCamera_00242014(pos, rot, showOnly, imm, this).GetEnumerator();
	}

	public virtual void fillInList(UnitDataBranchItem item)
	{
		Component[] componentsInChildren = main3d.GetComponentsInChildren(typeof(UpgradesPlatformUnit), includeInactive: true);
		UnitDataBranchItem[] array = new UnitDataBranchItem[componentsInChildren.Length];
		int i = 0;
		Component[] array2 = componentsInChildren;
		for (int length = array2.Length; i < length; i++)
		{
			if (((UpgradesPlatformUnit)array2[i]).item.getUniqueId() == item.getUniqueId() && ((UpgradesPlatformUnit)array2[i]).item.type == item.type)
			{
				currentSelectedType = ((item.type != UnitDataBranchType.Unit) ? 1 : 0);
				currentSelectedIndex = ((UpgradesPlatformUnit)array2[i]).index;
				currentSelectedBranch = ((UpgradesPlatformUnit)array2[i]).item.unitDataBranch.id;
				currentSelectedUnit = (UpgradesPlatformUnit)array2[i];
				break;
			}
		}
	}

	public virtual UnitDataBranchItem[] getList()
	{
		Component[] componentsInChildren = main3d.GetComponentsInChildren(typeof(UpgradesPlatformUnit), includeInactive: true);
		UnitDataBranchItem[] array = new UnitDataBranchItem[componentsInChildren.Length];
		int num = 0;
		int i = 0;
		Component[] array2 = componentsInChildren;
		for (int length = array2.Length; i < length; i++)
		{
			array[num] = ((UpgradesPlatformUnit)array2[i]).item;
			num++;
		}
		return array;
	}

	private void init()
	{
		if (!inited)
		{
			inited = true;
			GlobalUnitList.generateList(UnitDataBranchType.Unit);
			GlobalUnitList.generateList(UnitDataBranchType.Tower);
			GameObject gameObject = null;
			gameObject = GameObject.FindWithTag("UICamera");
			if (gameObject != null)
			{
				App.uiCamera = gameObject.camera;
			}
			gameObject = GameObject.FindWithTag("Menu3DCamera");
			if (gameObject != null)
			{
				App.mainCamera = gameObject.camera;
			}
			unitsTable.Start();
			towersTable.Start();
			generateList("OnUnitBranchSelect", unitsItem, unitsBack, unitsTable, GlobalUnitList.unitDataConfig.unitsObjectBranches);
			currentSelectedBranch = currentSelectedBranchDefault;
			generateList("OnTowerBranchSelect", towersItem, towersBack, towersTable, GlobalUnitList.unitDataConfig.towersObjectBranches);
			unitsItem.init();
			towersItem.init();
		}
	}

	private void generateList(string functionName, UpgradesItem item, Transform back, UITable uiTable, Transform list)
	{
		int num = 0;
		GameObject gameObject = null;
		Transform transform = null;
		UILabel uILabel = null;
		Bounds bounds = default(Bounds);
		int num2 = 0;
		int i = 0;
		Component[] componentsInChildren = uiTable.GetComponentsInChildren(typeof(Transform), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			if ((Transform)componentsInChildren[i] != null && ((Transform)componentsInChildren[i]).parent == uiTable.transform)
			{
				UnityEngine.Object.DestroyImmediate(((Transform)componentsInChildren[i]).gameObject);
			}
		}
		int j = 0;
		Component[] componentsInChildren2 = list.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true);
		for (int length2 = componentsInChildren2.Length; j < length2; j++)
		{
			if (((UnitDataBranch)componentsInChildren2[j]).visible && ((UnitDataBranch)componentsInChildren2[j]).transform.parent == list)
			{
				if (num2 == 0)
				{
					num = ((UnitDataBranch)componentsInChildren2[j]).id;
				}
				gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Upgrades/MenuBranch") as GameObject)) as GameObject;
				gameObject.name = "Item-" + num2;
				gameObject.transform.parent = uiTable.transform;
				gameObject.transform.localScale = Vector3.one;
				gameObject.transform.localPosition = Vector3.zero;
				uILabel = ((UILabel)gameObject.GetComponentInChildren(typeof(UILabel))) as UILabel;
				transform = (((UISprite)gameObject.GetComponentInChildren(typeof(UISprite))) as UISprite).transform;
				(((StorageInt)gameObject.GetComponent(typeof(StorageInt))) as StorageInt).value = num2;
				uILabel.text = ((UnitDataBranch)componentsInChildren2[j]).title;
				(((StorageInt)uILabel.GetComponent(typeof(StorageInt))) as StorageInt).value = ((UnitDataBranch)componentsInChildren2[j]).id;
				transform.localScale = Vector3.zero;
				float x = NGUIMath.CalculateRelativeWidgetBounds(gameObject.transform).size.x + 10f;
				Vector3 localScale = transform.localScale;
				float num3 = (localScale.x = x);
				Vector3 vector = (transform.localScale = localScale);
				float y = 50f;
				Vector3 localScale2 = transform.localScale;
				float num4 = (localScale2.y = y);
				Vector3 vector3 = (transform.localScale = localScale2);
				float z = 1f;
				Vector3 localScale3 = transform.localScale;
				float num5 = (localScale3.z = z);
				Vector3 vector5 = (transform.localScale = localScale3);
				(((StorageInt)transform.GetComponent(typeof(StorageInt))) as StorageInt).value = ((UnitDataBranch)componentsInChildren2[j]).id;
				UIButtonMessage uIButtonMessage = ((UIButtonMessage)transform.GetComponent(typeof(UIButtonMessage))) as UIButtonMessage;
				uIButtonMessage.target = this.gameObject;
				uIButtonMessage.functionName = functionName;
				uIButtonMessage = null;
				transform = null;
				gameObject = null;
				item.init3D(num2, (UnitDataBranch)componentsInChildren2[j]);
				num2++;
			}
		}
		uiTable.Reposition();
		currentSelectedBranchDefault = num;
	}
}
