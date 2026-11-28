using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class UnitButton : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024updateNormal_00241571 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal UnitDataBranchItem _0024unit_00241572;

			internal string _0024spriteName_00241573;

			internal UnitButton _0024self__00241574;

			public _0024(UnitDataBranchItem unit, string spriteName, UnitButton self_)
			{
				_0024unit_00241572 = unit;
				_0024spriteName_00241573 = spriteName;
				_0024self__00241574 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241574.currentLink = _0024self__00241574.normal;
					_0024self__00241574.setBranch(_0024unit_00241572);
					_0024self__00241574.upgradeListInited = false;
					_0024self__00241574.downgradeListInited = false;
					result = (Yield(2, new WaitForSeconds(_0024self__00241574.slideDuration)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241574.setIcon(_0024spriteName_00241573);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UnitDataBranchItem _0024unit_00241575;

		internal string _0024spriteName_00241576;

		internal UnitButton _0024self__00241577;

		public _0024updateNormal_00241571(UnitDataBranchItem unit, string spriteName, UnitButton self_)
		{
			_0024unit_00241575 = unit;
			_0024spriteName_00241576 = spriteName;
			_0024self__00241577 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024unit_00241575, _0024spriteName_00241576, _0024self__00241577);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024openUnit_00241578 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal GameObject _0024castObject_00241579;

			internal UnitButton _0024self__00241580;

			public _0024(GameObject castObject, UnitButton self_)
			{
				_0024castObject_00241579 = castObject;
				_0024self__00241580 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241580.inProgress)
					{
						goto case 1;
					}
					_0024self__00241580.inProgress = true;
					if (_0024self__00241580.buildingMain.canOpenUnit(_0024self__00241580.openCost))
					{
						result = (Yield(2, _0024self__00241580.StartCoroutine_Auto(_0024self__00241580.slideImage(_0024castObject_00241579.transform, _0024self__00241580.normal[0].button, _0024self__00241580.slideDuration))) ? 1 : 0);
						break;
					}
					goto IL_00cb;
				case 2:
					_0024self__00241580.buildingMain.openUnit(_0024self__00241580.openCost);
					_0024self__00241580.opened = true;
					goto IL_00cb;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00cb:
					_0024self__00241580.inProgress = false;
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024castObject_00241581;

		internal UnitButton _0024self__00241582;

		public _0024openUnit_00241578(GameObject castObject, UnitButton self_)
		{
			_0024castObject_00241581 = castObject;
			_0024self__00241582 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024castObject_00241581, _0024self__00241582);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024downgradeUnit_00241583 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal StorageBranch _0024stBranch_00241584;

			internal GameObject _0024castObject_00241585;

			internal UnitButton _0024self__00241586;

			public _0024(GameObject castObject, UnitButton self_)
			{
				_0024castObject_00241585 = castObject;
				_0024self__00241586 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241586.inProgress)
					{
						goto case 1;
					}
					_0024self__00241586.inProgress = true;
					_0024stBranch_00241584 = ((StorageBranch)_0024castObject_00241585.GetComponent(typeof(StorageBranch))) as StorageBranch;
					result = (Yield(2, _0024self__00241586.StartCoroutine_Auto(_0024self__00241586.doUnit(_0024castObject_00241585, -_0024self__00241586.downgrade[0].cost))) ? 1 : 0);
					break;
				case 2:
					_0024self__00241586.inProgress = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024castObject_00241587;

		internal UnitButton _0024self__00241588;

		public _0024downgradeUnit_00241583(GameObject castObject, UnitButton self_)
		{
			_0024castObject_00241587 = castObject;
			_0024self__00241588 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024castObject_00241587, _0024self__00241588);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024upgradeUnit_00241589 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal StorageInt _0024stInt_00241590;

			internal GameObject _0024castObject_00241591;

			internal UnitButton _0024self__00241592;

			public _0024(GameObject castObject, UnitButton self_)
			{
				_0024castObject_00241591 = castObject;
				_0024self__00241592 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!_0024self__00241592.inProgress)
					{
						_0024self__00241592.inProgress = true;
						_0024stInt_00241590 = ((StorageInt)_0024castObject_00241591.GetComponent(typeof(StorageInt))) as StorageInt;
						if (_0024stInt_00241590.value != 0)
						{
							if (_0024stInt_00241590 != null && _0024self__00241592.buildingMain.checkUpgradeUnit(_0024self__00241592.upgrades[_0024stInt_00241590.value - 1].cost))
							{
								result = (Yield(2, _0024self__00241592.StartCoroutine_Auto(_0024self__00241592.doUnit(_0024castObject_00241591, _0024self__00241592.upgrades[_0024stInt_00241590.value - 1].cost))) ? 1 : 0);
								break;
							}
							goto case 2;
						}
					}
					goto case 1;
				case 2:
					_0024self__00241592.inProgress = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024castObject_00241593;

		internal UnitButton _0024self__00241594;

		public _0024upgradeUnit_00241589(GameObject castObject, UnitButton self_)
		{
			_0024castObject_00241593 = castObject;
			_0024self__00241594 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024castObject_00241593, _0024self__00241594);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024doUnit_00241595 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal StorageBranch _0024stBranch_00241596;

			internal GameObject _0024castObject_00241597;

			internal int _0024wood_00241598;

			internal UnitButton _0024self__00241599;

			public _0024(GameObject castObject, int wood, UnitButton self_)
			{
				_0024castObject_00241597 = castObject;
				_0024wood_00241598 = wood;
				_0024self__00241599 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024stBranch_00241596 = ((StorageBranch)_0024castObject_00241597.GetComponent(typeof(StorageBranch))) as StorageBranch;
					result = (Yield(2, _0024self__00241599.StartCoroutine_Auto(_0024self__00241599.slideImage(_0024castObject_00241597.transform, _0024self__00241599.normal[0].button, _0024self__00241599.slideDuration))) ? 1 : 0);
					break;
				case 2:
					_0024self__00241599.buildingMain.upgradeUnit(_0024self__00241599.index, _0024wood_00241598, _0024stBranch_00241596);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024castObject_00241600;

		internal int _0024wood_00241601;

		internal UnitButton _0024self__00241602;

		public _0024doUnit_00241595(GameObject castObject, int wood, UnitButton self_)
		{
			_0024castObject_00241600 = castObject;
			_0024wood_00241601 = wood;
			_0024self__00241602 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024castObject_00241600, _0024wood_00241601, _0024self__00241602);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024slideImage_00241603 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal UISprite _0024sourceSprite_00241604;

			internal GameObject _0024newImage_00241605;

			internal UISprite _0024sprite_00241606;

			internal float _0024_0024935_00241607;

			internal Color _0024_0024936_00241608;

			internal Transform _0024from_00241609;

			internal Transform _0024to_00241610;

			internal float _0024duration_00241611;

			internal UnitButton _0024self__00241612;

			public _0024(Transform from, Transform to, float duration, UnitButton self_)
			{
				_0024from_00241609 = from;
				_0024to_00241610 = to;
				_0024duration_00241611 = duration;
				_0024self__00241612 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024sourceSprite_00241604 = ((UISprite)_0024from_00241609.GetComponent(typeof(UISprite))) as UISprite;
					if (_0024sourceSprite_00241604 != null)
					{
						_0024newImage_00241605 = new GameObject("SlideImage");
						_0024newImage_00241605.transform.parent = _0024self__00241612.transform.parent;
						_0024newImage_00241605.layer = _0024self__00241612.gameObject.layer;
						_0024sprite_00241606 = ((UISprite)_0024newImage_00241605.AddComponent(typeof(UISprite))) as UISprite;
						_0024sprite_00241606.atlas = _0024sourceSprite_00241604.atlas;
						_0024sprite_00241606.spriteName = _0024sourceSprite_00241604.spriteName;
						_0024sprite_00241606.depth = 50;
						_0024sprite_00241606.color = Color.white;
						float num = (_0024_0024935_00241607 = 0.5f);
						Color color = (_0024_0024936_00241608 = _0024sprite_00241606.color);
						float num2 = (_0024_0024936_00241608.a = _0024_0024935_00241607);
						Color color2 = (_0024sprite_00241606.color = _0024_0024936_00241608);
						_0024newImage_00241605.transform.localScale = _0024from_00241609.localScale;
						_0024newImage_00241605.transform.localPosition = Vector3.zero;
						TweenTransform.Begin(_0024newImage_00241605, _0024duration_00241611, _0024from_00241609, _0024to_00241610);
						result = (Yield(2, new WaitForSeconds(_0024duration_00241611)) ? 1 : 0);
						break;
					}
					goto IL_01f2;
				case 2:
					TweenColor.Begin(_0024newImage_00241605, _0024duration_00241611, new Color(1f, 1f, 1f, 0f));
					UnityEngine.Object.Destroy(_0024newImage_00241605, _0024duration_00241611);
					goto IL_01f2;
				case 1:
					{
						result = 0;
						break;
					}
					IL_01f2:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal Transform _0024from_00241613;

		internal Transform _0024to_00241614;

		internal float _0024duration_00241615;

		internal UnitButton _0024self__00241616;

		public _0024slideImage_00241603(Transform from, Transform to, float duration, UnitButton self_)
		{
			_0024from_00241613 = from;
			_0024to_00241614 = to;
			_0024duration_00241615 = duration;
			_0024self__00241616 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024from_00241613, _0024to_00241614, _0024duration_00241615, _0024self__00241616);
		}
	}

	public Transform maxOut;

	public int index;

	public bool iconOnDisabled;

	public ButtonLinks[] normal;

	public ButtonLinks[] upgrades;

	public ButtonLinks[] downgrade;

	private bool opened;

	private bool openedActive;

	private int openCost;

	private bool[] upgradesStates;

	private bool[] upgradesStatesHide;

	private BuildingMain buildingMain;

	private bool upgradeListInited;

	private bool downgradeListInited;

	private int upgradeListCount;

	private ButtonLinks[] currentLink;

	private int selectedIndex;

	private float slideDuration;

	private bool inProgress;

	private int oldSumm;

	public UnitButton()
	{
		iconOnDisabled = true;
		upgradeListCount = 1;
		currentLink = normal;
		slideDuration = 0.5f;
	}

	private ButtonLinks link()
	{
		return currentLink[selectedIndex];
	}

	private void setBranch(UnitDataBranchItem unit)
	{
		StorageBranch storageBranch = ((StorageBranch)link().button.GetComponent(typeof(StorageBranch))) as StorageBranch;
		if ((bool)storageBranch)
		{
			storageBranch.setValue(unit);
		}
	}

	public virtual void Awake()
	{
		endUpgrade();
	}

	public virtual void init(int index, BuildingMain buildingMain, UnitDataBranchItem unit)
	{
		this.buildingMain = buildingMain;
		link().initUI();
		UnityEngine.Object.Destroy(((UIPanel)GetComponent(typeof(UIPanel))) as UIPanel);
		setBranch(unit);
		StorageInt storageInt = ((StorageInt)link().button.GetComponent(typeof(StorageInt))) as StorageInt;
		if ((bool)storageInt)
		{
			storageInt.value = index;
		}
	}

	public virtual IEnumerator updateNormal(UnitDataBranchItem unit, string spriteName)
	{
		return new _0024updateNormal_00241571(unit, spriteName, this).GetEnumerator();
	}

	public virtual bool isOpened()
	{
		return opened;
	}

	public virtual void setOpen(bool state)
	{
		if (link().openCost != null)
		{
			link().openCost.gameObject.SetActive(!state);
			link().container.gameObject.SetActive(state);
			opened = state;
		}
	}

	public virtual void setOpenActive(bool state)
	{
		if (link().openCost != null)
		{
			link().openCost.Find("Button").gameObject.SetActive(state);
			link().openCost.Find("Disabled").gameObject.SetActive(!state);
			openedActive = state;
		}
	}

	public virtual void setOpenCost(int wood)
	{
		openCost = wood;
		if (wood == 0)
		{
			setOpen(state: true);
			return;
		}
		if ((bool)link().ui.openCost)
		{
			link().ui.openCost.text = wood.ToString();
		}
		setOpen(state: false);
	}

	public virtual int getCost()
	{
		return link().cost;
	}

	public virtual void setCost(int wood)
	{
		link().cost = wood;
		if ((bool)link().ui.label)
		{
			link().ui.label.text = wood.ToString();
		}
	}

	public virtual void setIcon(string spriteName)
	{
		link().ui.button.spriteName = spriteName;
		if (link().ui.openButton != null)
		{
			link().ui.openButton.spriteName = spriteName;
			link().ui.openDisabled.spriteName = spriteName;
		}
		if (iconOnDisabled)
		{
			link().ui.disabled.spriteName = spriteName;
		}
	}

	public virtual void setActive()
	{
		link().button.gameObject.SetActive(value: true);
		link().disabled.gameObject.SetActive(value: false);
	}

	public virtual void setInactive()
	{
		link().button.gameObject.SetActive(value: false);
		link().disabled.gameObject.SetActive(value: true);
	}

	public virtual void hide()
	{
		link().container.gameObject.SetActive(value: false);
	}

	public virtual void show()
	{
		link().container.gameObject.SetActive(value: true);
	}

	public virtual void setBranchLimit()
	{
		maxOut.gameObject.SetActive(value: true);
	}

	public virtual void unsetBranchLimit()
	{
		maxOut.gameObject.SetActive(value: false);
	}

	public virtual void setProgress(float value)
	{
		if ((bool)link().ui.highlight)
		{
			(link().ui.highlight as UIFilledSprite).fillAmount = value;
		}
	}

	public virtual void setUpgradeStates(bool[] states, bool[] statesHide)
	{
		upgradesStates = states;
		upgradesStatesHide = statesHide;
	}

	public virtual bool downgradesInited()
	{
		return downgradeListInited;
	}

	public virtual void setDowngradesInited()
	{
		downgradeListInited = true;
	}

	public virtual bool upgradesInited()
	{
		return upgradeListInited;
	}

	public virtual void setUpgradesInited(int count)
	{
		upgradeListCount = count;
		upgradeListInited = true;
	}

	public virtual void startUpgrade(int index)
	{
		currentLink = upgrades;
		selectedIndex = index;
	}

	public virtual void endUpgrade()
	{
		currentLink = normal;
		selectedIndex = 0;
	}

	public virtual void startDowngrade(int index)
	{
		currentLink = downgrade;
		selectedIndex = index;
	}

	public virtual void endDowngrade()
	{
		currentLink = normal;
		selectedIndex = 0;
	}

	public virtual bool showUpgrades()
	{
		int num = 0;
		int i = 0;
		ButtonLinks[] array = upgrades;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i].container)
			{
				array[i].container.gameObject.SetActive(value: true);
			}
		}
		bool flag = false;
		for (int j = 0; j < upgrades.Length; j++)
		{
			flag = ((j < upgradeListCount) ? true : false);
			startUpgrade(j);
			if (j < upgradesStatesHide.Length && upgradesStatesHide[j])
			{
				flag = false;
			}
			if (flag)
			{
				show();
				if (upgradesStates[j])
				{
					num++;
					setActive();
				}
				else
				{
					setInactive();
				}
			}
			else
			{
				hide();
			}
			endUpgrade();
		}
		int result;
		if (oldSumm != num)
		{
			result = 1;
		}
		else
		{
			oldSumm = num;
			result = 0;
		}
		return (byte)result != 0;
	}

	public virtual void hideUpgrades()
	{
		int i = 0;
		ButtonLinks[] array = upgrades;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i].container)
			{
				array[i].container.gameObject.SetActive(value: false);
			}
		}
	}

	public virtual void showDowngrade()
	{
		show();
		setActive();
	}

	public virtual void hideDowngrade()
	{
		int i = 0;
		ButtonLinks[] array = downgrade;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i].container)
			{
				array[i].container.gameObject.SetActive(value: false);
			}
		}
	}

	public virtual IEnumerator openUnit(GameObject castObject)
	{
		return new _0024openUnit_00241578(castObject, this).GetEnumerator();
	}

	public virtual void addUnitList(GameObject castObject)
	{
		StartCoroutine_Auto(buildingMain.addUnitList(castObject));
	}

	public virtual IEnumerator downgradeUnit(GameObject castObject)
	{
		return new _0024downgradeUnit_00241583(castObject, this).GetEnumerator();
	}

	public virtual IEnumerator upgradeUnit(GameObject castObject)
	{
		return new _0024upgradeUnit_00241589(castObject, this).GetEnumerator();
	}

	private IEnumerator doUnit(GameObject castObject, int wood)
	{
		return new _0024doUnit_00241595(castObject, wood, this).GetEnumerator();
	}

	private IEnumerator slideImage(Transform from, Transform to, float duration)
	{
		return new _0024slideImage_00241603(from, to, duration, this).GetEnumerator();
	}
}
