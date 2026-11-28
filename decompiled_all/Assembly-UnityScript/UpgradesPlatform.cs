using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class UpgradesPlatform : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024showAllWait_00242026 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal UpgradesPlatformUnit _0024p_00242027;

			internal int _0024_0024772_00242028;

			internal UpgradesPlatformUnit[] _0024_0024773_00242029;

			internal int _0024_0024774_00242030;

			internal UpgradesPlatform _0024self__00242031;

			public _0024(UpgradesPlatform self_)
			{
				_0024self__00242031 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!_0024self__00242031.inited)
					{
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024_0024772_00242028 = 0;
					_0024_0024773_00242029 = _0024self__00242031.platforms;
					for (_0024_0024774_00242030 = _0024_0024773_00242029.Length; _0024_0024772_00242028 < _0024_0024774_00242030; _0024_0024772_00242028++)
					{
						_0024self__00242031.StartCoroutine_Auto(_0024_0024773_00242029[_0024_0024772_00242028].show(showOnly: false));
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

		internal UpgradesPlatform _0024self__00242032;

		public _0024showAllWait_00242026(UpgradesPlatform self_)
		{
			_0024self__00242032 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00242032);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnShowWait_00242033 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal UpgradesPlatformUnit _0024p_00242034;

			internal int _0024_0024776_00242035;

			internal UpgradesPlatformUnit[] _0024_0024777_00242036;

			internal int _0024_0024778_00242037;

			internal UpgradesPlatform _0024self__00242038;

			public _0024(UpgradesPlatform self_)
			{
				_0024self__00242038 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!_0024self__00242038.inited)
					{
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024_0024776_00242035 = 0;
					_0024_0024777_00242036 = _0024self__00242038.platforms;
					for (_0024_0024778_00242037 = _0024_0024777_00242036.Length; _0024_0024776_00242035 < _0024_0024778_00242037; _0024_0024776_00242035++)
					{
						_0024self__00242038.StartCoroutine_Auto(_0024_0024777_00242036[_0024_0024776_00242035].OnShow());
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

		internal UpgradesPlatform _0024self__00242039;

		public _0024OnShowWait_00242033(UpgradesPlatform self_)
		{
			_0024self__00242039 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00242039);
		}
	}

	public UpgradesPlatformUnit[] platforms;

	private bool initing;

	private bool inited;

	public int index;

	public int branch;

	private UnitDataBranch branchItem;

	public UpgradesMain main;

	public virtual void init(UpgradesItem upItem, int index, UnitDataBranch branch)
	{
		if (!initing)
		{
			initing = true;
			inited = false;
			this.index = index;
			this.branch = branch.id;
			branchItem = branch;
			main = upItem.main;
			initUnits(index, branch);
		}
	}

	public virtual void OnSwitchDestroy()
	{
		int num = 0;
		int i = 0;
		Component[] componentsInChildren = branchItem.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			platforms[num].hideUnit();
			num++;
		}
	}

	public virtual void OnSwitchInit()
	{
		int num = 0;
		int i = 0;
		Component[] componentsInChildren = branchItem.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			platforms[num].showUnit();
			num++;
		}
	}

	private void initUnits(int index, UnitDataBranch branch)
	{
		int num = 0;
		int i = 0;
		Component[] componentsInChildren = branch.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			platforms[num].platform = this;
			platforms[num].init((UnitDataBranchItem)componentsInChildren[i], index, branch.type);
			num++;
		}
		inited = true;
	}

	public virtual void showOnly(UpgradesPlatformUnit only)
	{
		int i = 0;
		UpgradesPlatformUnit[] array = platforms;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] == only)
			{
				StartCoroutine_Auto(array[i].show(showOnly: true));
			}
			else
			{
				StartCoroutine_Auto(array[i].hide());
			}
		}
	}

	public virtual void showAll()
	{
		StartCoroutine(showAllWait());
	}

	private IEnumerator showAllWait()
	{
		return new _0024showAllWait_00242026(this).GetEnumerator();
	}

	public virtual void OnShow()
	{
		StartCoroutine(OnShowWait());
	}

	private IEnumerator OnShowWait()
	{
		return new _0024OnShowWait_00242033(this).GetEnumerator();
	}
}
