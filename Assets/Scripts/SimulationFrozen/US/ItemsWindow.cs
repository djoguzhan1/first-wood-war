using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class ItemsWindow : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024show_00241551 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemWindow _0024iw_00241552;

			internal IEnumerator _0024_0024iterator_00241135_00241553;

			internal IEnumerator _0024_0024iterator_00241136_00241554;

			internal Transform _0024tr_00241555;

			internal ItemsWindow _0024self__00241556;

			public _0024(Transform tr, ItemsWindow self_)
			{
				_0024tr_00241555 = tr;
				_0024self__00241556 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!_0024self__00241556.canShow())
					{
						goto case 1;
					}
					_0024self__00241556.doing = true;
					_0024iw_00241552 = null;
					_0024_0024iterator_00241135_00241553 = _0024self__00241556.objects.GetEnumerator();
					while (_0024_0024iterator_00241135_00241553.MoveNext())
					{
						object obj2 = _0024_0024iterator_00241135_00241553.Current;
						if (!(obj2 is ItemWindow))
						{
							obj2 = RuntimeServices.Coerce(obj2, typeof(ItemWindow));
						}
						_0024iw_00241552 = (ItemWindow)obj2;
						_0024self__00241556.StartCoroutine_Auto(_0024iw_00241552.hide(immediate: true));
					}
					_0024self__00241556.StartCoroutine_Auto(CameraEffect.current.play(_0024tr_00241555, CameraEffectList.Rotation));
					result = (Yield(2, _0024self__00241556.StartCoroutine_Auto(CameraEffect.current.waitStarted())) ? 1 : 0);
					break;
				case 2:
					_0024self__00241556.colliderObject.enabled = true;
					_0024self__00241556.init();
					_0024_0024iterator_00241136_00241554 = _0024self__00241556.objects.GetEnumerator();
					while (_0024_0024iterator_00241136_00241554.MoveNext())
					{
						object obj = _0024_0024iterator_00241136_00241554.Current;
						if (!(obj is ItemWindow))
						{
							obj = RuntimeServices.Coerce(obj, typeof(ItemWindow));
						}
						_0024iw_00241552 = (ItemWindow)obj;
						_0024self__00241556.StartCoroutine_Auto(_0024iw_00241552.show());
					}
					_0024self__00241556.doing = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Transform _0024tr_00241557;

		internal ItemsWindow _0024self__00241558;

		public _0024show_00241551(Transform tr, ItemsWindow self_)
		{
			_0024tr_00241557 = tr;
			_0024self__00241558 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024tr_00241557, _0024self__00241558);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hide_00241559 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemsWindow _0024self__00241560;

			public _0024(ItemsWindow self_)
			{
				_0024self__00241560 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241560.StartCoroutine_Auto(_0024self__00241560.hide(immediate: false))) ? 1 : 0);
					break;
				case 2:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal ItemsWindow _0024self__00241561;

		public _0024hide_00241559(ItemsWindow self_)
		{
			_0024self__00241561 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241561);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hide_00241562 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal ItemWindow _0024iw_00241563;

			internal int _0024_0024432_00241564;

			internal ItemWindow[] _0024_0024433_00241565;

			internal int _0024_0024434_00241566;

			internal bool _0024immediate_00241567;

			internal ItemsWindow _0024self__00241568;

			public _0024(bool immediate, ItemsWindow self_)
			{
				_0024immediate_00241567 = immediate;
				_0024self__00241568 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!_0024immediate_00241567 && !_0024self__00241568.canHide())
					{
						goto case 1;
					}
					_0024self__00241568.doing = true;
					_0024self__00241568.colliderObject.enabled = false;
					_0024self__00241568.init();
					_0024_0024432_00241564 = 0;
					_0024_0024433_00241565 = _0024self__00241568.objects;
					for (_0024_0024434_00241566 = _0024_0024433_00241565.Length; _0024_0024432_00241564 < _0024_0024434_00241566; _0024_0024432_00241564++)
					{
						_0024self__00241568.StartCoroutine_Auto(_0024_0024433_00241565[_0024_0024432_00241564].hide(_0024immediate_00241567));
					}
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					if (!_0024immediate_00241567)
					{
						result = (Yield(3, _0024self__00241568.StartCoroutine_Auto(CameraEffect.current.stop(CameraEffectList.Rotation))) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					_0024self__00241568.doing = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024immediate_00241569;

		internal ItemsWindow _0024self__00241570;

		public _0024hide_00241562(bool immediate, ItemsWindow self_)
		{
			_0024immediate_00241569 = immediate;
			_0024self__00241570 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024immediate_00241569, _0024self__00241570);
		}
	}

	public BoxCollider colliderObject;

	public BuildingMain buildingMain;

	public PlayerMain playerMain;

	public bool hasInfoButton;

	private ItemWindow[] objects;

	private bool inited;

	private bool hided;

	private bool doing;

	public virtual void reinit()
	{
		inited = false;
		init();
	}

	private void init()
	{
		if (inited)
		{
			return;
		}
		colliderObject.center = new Vector3(0f, 0f, 50f);
		colliderObject.size = new Vector3(4000f, 4000f, 1f);
		ItemWindow itemWindow = null;
		int num = 0;
		int num2 = 0;
		num = 0;
		IEnumerator enumerator = GetComponentsInChildren(typeof(ItemWindow), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is ItemWindow))
			{
				obj = RuntimeServices.Coerce(obj, typeof(ItemWindow));
			}
			itemWindow = (ItemWindow)obj;
			itemWindow.itemsWindow = this;
			itemWindow.init();
			num++;
		}
		objects = new ItemWindow[num];
		num = 0;
		num2 = 0;
		int num3 = 0;
		IEnumerator enumerator2 = GetComponentsInChildren(typeof(ItemWindow), includeInactive: true).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is ItemWindow))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(ItemWindow));
			}
			itemWindow = (ItemWindow)obj2;
			if (hasInfoButton && itemWindow.index == -1)
			{
				objects[num] = itemWindow;
				itemWindow.calcPosition();
			}
			else
			{
				objects[num] = itemWindow;
				itemWindow.side = num3 % 2;
				if (itemWindow.side == 0)
				{
					num2++;
				}
				itemWindow.index = num2;
				itemWindow.calcPosition();
				num3++;
			}
			itemWindow.afterInit();
			num++;
		}
		inited = true;
	}

	public virtual void OnDoSell(StorageBranch stBranch)
	{
		if ((bool)playerMain)
		{
			playerMain.sellTower();
		}
		else if ((bool)buildingMain)
		{
			buildingMain.playerMain.sellTower();
		}
	}

	public virtual void OnDo(StorageBranch stBranch)
	{
		if ((bool)playerMain)
		{
			playerMain.chooseTurret(stBranch);
		}
		else if ((bool)buildingMain)
		{
			buildingMain.playerMain.chooseTurret(stBranch);
		}
	}

	public virtual void OnBuildUnit(StorageBranch stBranch)
	{
		if ((bool)buildingMain && (bool)playerMain)
		{
			buildingMain.unitBuildCast(playerMain.villageBuildPosition, stBranch);
		}
	}

	public virtual void OnHide()
	{
		if ((bool)playerMain)
		{
			StartCoroutine_Auto(playerMain.hideVillageWindow());
			playerMain.hideTurretWindow();
		}
		else if ((bool)buildingMain)
		{
			buildingMain.playerMain.hideTurretWindow();
		}
	}

	public virtual bool canShow()
	{
		return CameraEffect.current.isFree() && !doing;
	}

	public virtual bool canHide()
	{
		return !CameraEffect.current.isFree() && !doing;
	}

	public virtual IEnumerator show(Transform tr)
	{
		return new _0024show_00241551(tr, this).GetEnumerator();
	}

	public virtual IEnumerator hide()
	{
		return new _0024hide_00241559(this).GetEnumerator();
	}

	public virtual IEnumerator hide(bool immediate)
	{
		return new _0024hide_00241562(immediate, this).GetEnumerator();
	}
}
