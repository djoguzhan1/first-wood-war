using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class UpgradesItem : MonoBehaviourExt
{
	[Serializable]
	public enum Type
	{
		Units,
		Towers
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnBranchSelect_00241942 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal GameObject _0024w_00241943;

			internal IEnumerator _0024_0024iterator_00241181_00241944;

			internal int _0024index_00241945;

			internal int _0024branchId_00241946;

			internal bool _0024imm_00241947;

			internal UpgradesItem _0024self__00241948;

			public _0024(int index, int branchId, bool imm, UpgradesItem self_)
			{
				_0024index_00241945 = index;
				_0024branchId_00241946 = branchId;
				_0024imm_00241947 = imm;
				_0024self__00241948 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241948.prevIndex >= 0)
					{
						(((UpgradesPlatform)_0024self__00241948.platforms[_0024self__00241948.prevIndex].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform).OnSwitchDestroy();
					}
					(((UpgradesPlatform)_0024self__00241948.platforms[_0024index_00241945].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform).OnSwitchInit();
					(((UpgradesPlatform)_0024self__00241948.platforms[_0024index_00241945].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform).OnShow();
					_0024self__00241948.prevIndex = _0024index_00241945;
					_0024w_00241943 = null;
					_0024_0024iterator_00241181_00241944 = _0024self__00241948.showWidgets.GetEnumerator();
					while (_0024_0024iterator_00241181_00241944.MoveNext())
					{
						object obj = _0024_0024iterator_00241181_00241944.Current;
						if (!(obj is GameObject))
						{
							obj = RuntimeServices.Coerce(obj, typeof(GameObject));
						}
						_0024w_00241943 = (GameObject)obj;
						if (_0024imm_00241947)
						{
							if ((((StorageInt)_0024w_00241943.GetComponent(typeof(StorageInt))) as StorageInt).value == _0024branchId_00241946)
							{
								(((UIWidget)_0024w_00241943.GetComponent(typeof(UIWidget))) as UIWidget).color = _0024self__00241948.activeColor;
							}
							else
							{
								(((UIWidget)_0024w_00241943.GetComponent(typeof(UIWidget))) as UIWidget).color = _0024self__00241948.inactiveColor;
							}
						}
						else if ((((StorageInt)_0024w_00241943.GetComponent(typeof(StorageInt))) as StorageInt).value == _0024branchId_00241946)
						{
							TweenColor.Begin(_0024w_00241943, 0.3f, _0024self__00241948.activeColor);
						}
						else
						{
							TweenColor.Begin(_0024w_00241943, 0.3f, _0024self__00241948.inactiveColor);
						}
					}
					if (!_0024imm_00241947)
					{
						result = (Yield(2, new WaitForSeconds(0.3f)) ? 1 : 0);
						break;
					}
					goto case 2;
				case 2:
					_0024self__00241948.main.currentPlatform = ((UpgradesPlatform)_0024self__00241948.platforms[_0024index_00241945].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform;
					_0024self__00241948.main.switchCamera(_0024self__00241948.platforms[_0024index_00241945].position, _0024imm_00241947);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024index_00241949;

		internal int _0024branchId_00241950;

		internal bool _0024imm_00241951;

		internal UpgradesItem _0024self__00241952;

		public _0024OnBranchSelect_00241942(int index, int branchId, bool imm, UpgradesItem self_)
		{
			_0024index_00241949 = index;
			_0024branchId_00241950 = branchId;
			_0024imm_00241951 = imm;
			_0024self__00241952 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024index_00241949, _0024branchId_00241950, _0024imm_00241951, _0024self__00241952);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024show_00241953 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal GameObject _0024w_00241954;

			internal float _0024_00241074_00241955;

			internal Vector3 _0024_00241075_00241956;

			internal IEnumerator _0024_0024iterator_00241182_00241957;

			internal IEnumerator _0024_0024iterator_00241183_00241958;

			internal IEnumerator _0024_0024iterator_00241184_00241959;

			internal IEnumerator _0024_0024iterator_00241185_00241960;

			internal bool _0024imm_00241961;

			internal UpgradesItem _0024self__00241962;

			public _0024(bool imm, UpgradesItem self_)
			{
				_0024imm_00241961 = imm;
				_0024self__00241962 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
				{
					if (!_0024imm_00241961)
					{
						if (!_0024self__00241962.hided || _0024self__00241962.inProgress)
						{
							goto case 1;
						}
						_0024self__00241962.inProgress = true;
					}
					_0024w_00241954 = null;
					if (!_0024imm_00241961)
					{
						_0024self__00241962.showItem.gameObject.SetActive(value: true);
						_0024_0024iterator_00241184_00241959 = _0024self__00241962.hideWidgets.GetEnumerator();
						while (_0024_0024iterator_00241184_00241959.MoveNext())
						{
							object obj2 = _0024_0024iterator_00241184_00241959.Current;
							if (!(obj2 is GameObject))
							{
								obj2 = RuntimeServices.Coerce(obj2, typeof(GameObject));
							}
							_0024w_00241954 = (GameObject)obj2;
							TweenColor.Begin(_0024w_00241954, 0.3f, _0024self__00241962.hideColor);
						}
						TweenScale.Begin(_0024self__00241962.back.gameObject, 0.3f, _0024self__00241962.showSize);
						result = (Yield(2, new WaitForSeconds(0.3f)) ? 1 : 0);
						break;
					}
					float num = (_0024_00241074_00241955 = _0024self__00241962.showSize.x);
					Vector3 vector = (_0024_00241075_00241956 = _0024self__00241962.back.localScale);
					float num2 = (_0024_00241075_00241956.x = _0024_00241074_00241955);
					Vector3 vector2 = (_0024self__00241962.back.localScale = _0024_00241075_00241956);
					_0024self__00241962.showItem.gameObject.SetActive(value: true);
					_0024self__00241962.hideItem.gameObject.SetActive(value: false);
					_0024_0024iterator_00241182_00241957 = _0024self__00241962.hideWidgets.GetEnumerator();
					while (_0024_0024iterator_00241182_00241957.MoveNext())
					{
						object obj3 = _0024_0024iterator_00241182_00241957.Current;
						if (!(obj3 is GameObject))
						{
							obj3 = RuntimeServices.Coerce(obj3, typeof(GameObject));
						}
						_0024w_00241954 = (GameObject)obj3;
						(((UIWidget)_0024w_00241954.GetComponent(typeof(UIWidget))) as UIWidget).color = _0024self__00241962.hideColor;
					}
					_0024_0024iterator_00241183_00241958 = _0024self__00241962.showWidgets.GetEnumerator();
					while (_0024_0024iterator_00241183_00241958.MoveNext())
					{
						object obj4 = _0024_0024iterator_00241183_00241958.Current;
						if (!(obj4 is GameObject))
						{
							obj4 = RuntimeServices.Coerce(obj4, typeof(GameObject));
						}
						_0024w_00241954 = (GameObject)obj4;
						(((UIWidget)_0024w_00241954.GetComponent(typeof(UIWidget))) as UIWidget).color = _0024self__00241962.showColor;
					}
					goto IL_037e;
				}
				case 2:
					_0024_0024iterator_00241185_00241960 = _0024self__00241962.showWidgets.GetEnumerator();
					while (_0024_0024iterator_00241185_00241960.MoveNext())
					{
						object obj = _0024_0024iterator_00241185_00241960.Current;
						if (!(obj is GameObject))
						{
							obj = RuntimeServices.Coerce(obj, typeof(GameObject));
						}
						_0024w_00241954 = (GameObject)obj;
						TweenColor.Begin(_0024w_00241954, 0.3f, _0024self__00241962.showColor);
					}
					_0024self__00241962.hideItem.gameObject.SetActive(value: false);
					goto IL_037e;
				case 1:
					{
						result = 0;
						break;
					}
					IL_037e:
					if (_0024imm_00241961)
					{
						_0024self__00241962.slideOnStart();
					}
					_0024self__00241962.hided = false;
					_0024self__00241962.inProgress = false;
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024imm_00241963;

		internal UpgradesItem _0024self__00241964;

		public _0024show_00241953(bool imm, UpgradesItem self_)
		{
			_0024imm_00241963 = imm;
			_0024self__00241964 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024imm_00241963, _0024self__00241964);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hide_00241965 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal GameObject _0024w_00241966;

			internal float _0024_00241076_00241967;

			internal Vector3 _0024_00241077_00241968;

			internal IEnumerator _0024_0024iterator_00241186_00241969;

			internal IEnumerator _0024_0024iterator_00241187_00241970;

			internal IEnumerator _0024_0024iterator_00241188_00241971;

			internal IEnumerator _0024_0024iterator_00241189_00241972;

			internal bool _0024imm_00241973;

			internal UpgradesItem _0024self__00241974;

			public _0024(bool imm, UpgradesItem self_)
			{
				_0024imm_00241973 = imm;
				_0024self__00241974 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
				{
					if (!_0024imm_00241973)
					{
						if (_0024self__00241974.hided || _0024self__00241974.inProgress)
						{
							goto case 1;
						}
						_0024self__00241974.inProgress = true;
					}
					_0024w_00241966 = null;
					if (!_0024imm_00241973)
					{
						_0024self__00241974.hideItem.gameObject.SetActive(value: true);
						_0024_0024iterator_00241188_00241971 = _0024self__00241974.hideWidgets.GetEnumerator();
						while (_0024_0024iterator_00241188_00241971.MoveNext())
						{
							object obj = _0024_0024iterator_00241188_00241971.Current;
							if (!(obj is GameObject))
							{
								obj = RuntimeServices.Coerce(obj, typeof(GameObject));
							}
							_0024w_00241966 = (GameObject)obj;
							TweenColor.Begin(_0024w_00241966, 0.3f, _0024self__00241974.showColor);
						}
						_0024_0024iterator_00241189_00241972 = _0024self__00241974.showWidgets.GetEnumerator();
						while (_0024_0024iterator_00241189_00241972.MoveNext())
						{
							object obj2 = _0024_0024iterator_00241189_00241972.Current;
							if (!(obj2 is GameObject))
							{
								obj2 = RuntimeServices.Coerce(obj2, typeof(GameObject));
							}
							_0024w_00241966 = (GameObject)obj2;
							TweenColor.Begin(_0024w_00241966, 0.3f, _0024self__00241974.hideColor);
						}
						result = (Yield(2, new WaitForSeconds(0.3f)) ? 1 : 0);
						break;
					}
					float num = (_0024_00241076_00241967 = _0024self__00241974.hideSize.x);
					Vector3 vector = (_0024_00241077_00241968 = _0024self__00241974.back.localScale);
					float num2 = (_0024_00241077_00241968.x = _0024_00241076_00241967);
					Vector3 vector2 = (_0024self__00241974.back.localScale = _0024_00241077_00241968);
					_0024self__00241974.showItem.gameObject.SetActive(value: false);
					_0024self__00241974.hideItem.gameObject.SetActive(value: true);
					_0024_0024iterator_00241186_00241969 = _0024self__00241974.hideWidgets.GetEnumerator();
					while (_0024_0024iterator_00241186_00241969.MoveNext())
					{
						object obj3 = _0024_0024iterator_00241186_00241969.Current;
						if (!(obj3 is GameObject))
						{
							obj3 = RuntimeServices.Coerce(obj3, typeof(GameObject));
						}
						_0024w_00241966 = (GameObject)obj3;
						(((UIWidget)_0024w_00241966.GetComponent(typeof(UIWidget))) as UIWidget).color = _0024self__00241974.showColor;
					}
					_0024_0024iterator_00241187_00241970 = _0024self__00241974.showWidgets.GetEnumerator();
					while (_0024_0024iterator_00241187_00241970.MoveNext())
					{
						object obj4 = _0024_0024iterator_00241187_00241970.Current;
						if (!(obj4 is GameObject))
						{
							obj4 = RuntimeServices.Coerce(obj4, typeof(GameObject));
						}
						_0024w_00241966 = (GameObject)obj4;
						(((UIWidget)_0024w_00241966.GetComponent(typeof(UIWidget))) as UIWidget).color = _0024self__00241974.hideColor;
					}
					goto IL_037f;
				}
				case 2:
					TweenScale.Begin(_0024self__00241974.back.gameObject, 0.3f, _0024self__00241974.hideSize);
					_0024self__00241974.showItem.gameObject.SetActive(value: false);
					goto IL_037f;
				case 1:
					{
						result = 0;
						break;
					}
					IL_037f:
					if (_0024imm_00241973)
					{
						_0024self__00241974.slideOnStart();
					}
					_0024self__00241974.hided = true;
					_0024self__00241974.inProgress = false;
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024imm_00241975;

		internal UpgradesItem _0024self__00241976;

		public _0024hide_00241965(bool imm, UpgradesItem self_)
		{
			_0024imm_00241975 = imm;
			_0024self__00241976 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024imm_00241975, _0024self__00241976);
		}
	}

	public Type type;

	public float padding;

	public Transform back;

	public Transform showItem;

	public Transform hideItem;

	public UpgradesMain main;

	private Vector3 showSize;

	private Vector3 hideSize;

	private Color32 showColor;

	private Color32 hideColor;

	private Color32 activeColor;

	private Color32 inactiveColor;

	private GameObject[] showWidgets;

	private GameObject[] hideWidgets;

	private bool hided;

	private bool inProgress;

	private System.Collections.Generic.List<Transform> platforms;

	private Vector3 startPosition;

	private int prevIndex;

	private Vector3 invokePos;

	public UpgradesItem()
	{
		showColor = new Color32((byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue);
		hideColor = new Color32((byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue, (byte)0);
		activeColor = new Color32((byte)188, (byte)byte.MaxValue, (byte)0, (byte)byte.MaxValue);
		inactiveColor = new Color32((byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue);
		platforms = new System.Collections.Generic.List<Transform>();
		prevIndex = -1;
	}

	public virtual void init()
	{
		Bounds bounds = default(Bounds);
		showSize = NGUIMath.CalculateRelativeWidgetBounds(showItem).size;
		showSize.x += padding;
		showSize.z = 1f;
		hideSize = NGUIMath.CalculateRelativeWidgetBounds(hideItem).size;
		hideSize.x += padding / 2f;
		hideSize.z = 1f;
		int num = 0;
		UILabel uILabel = null;
		IEnumerator enumerator = showItem.GetComponentsInChildren(typeof(UILabel), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UILabel))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UILabel));
			}
			uILabel = (UILabel)obj;
			num++;
		}
		showWidgets = new GameObject[num];
		num = 0;
		IEnumerator enumerator2 = showItem.GetComponentsInChildren(typeof(UILabel), includeInactive: true).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is UILabel))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(UILabel));
			}
			uILabel = (UILabel)obj2;
			showWidgets[num] = uILabel.gameObject;
			num++;
		}
		num = 0;
		IEnumerator enumerator3 = hideItem.GetComponentsInChildren(typeof(UILabel), includeInactive: true).GetEnumerator();
		while (enumerator3.MoveNext())
		{
			object obj3 = enumerator3.Current;
			if (!(obj3 is UILabel))
			{
				obj3 = RuntimeServices.Coerce(obj3, typeof(UILabel));
			}
			uILabel = (UILabel)obj3;
			num++;
		}
		hideWidgets = new GameObject[num];
		num = 0;
		IEnumerator enumerator4 = hideItem.GetComponentsInChildren(typeof(UILabel), includeInactive: true).GetEnumerator();
		while (enumerator4.MoveNext())
		{
			object obj4 = enumerator4.Current;
			if (!(obj4 is UILabel))
			{
				obj4 = RuntimeServices.Coerce(obj4, typeof(UILabel));
			}
			uILabel = (UILabel)obj4;
			hideWidgets[num] = uILabel.gameObject;
			num++;
		}
		startPosition = transform.localPosition;
	}

	public virtual UpgradesPlatform getNextItem(int index)
	{
		index++;
		return (platforms.Count - 1 >= index) ? (((UpgradesPlatform)platforms[index].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform) : (((UpgradesPlatform)platforms[0].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform);
	}

	public virtual UpgradesPlatform getPrevItem(int index)
	{
		index--;
		return (index >= 0) ? (((UpgradesPlatform)platforms[index].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform) : (((UpgradesPlatform)platforms[platforms.Count - 1].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform);
	}

	public virtual void init3D(int index, UnitDataBranch branch)
	{
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Upgrades/UpgradesPlatform" + branch.type.ToString()) as GameObject)) as GameObject;
		platforms.Add(gameObject.transform);
		int index2 = platforms.Count - 1;
		platforms[index2].parent = main.main3d;
		platforms[index2].localScale = Vector3.one;
		platforms[index2].localPosition = Vector3.zero;
		float num = 0f;
		float num2 = 1f;
		if (type == Type.Towers)
		{
			num = 600f;
		}
		if (index == 0)
		{
			float y = num + 50f;
			Vector3 localPosition = platforms[index2].localPosition;
			float num3 = (localPosition.y = y);
			Vector3 vector = (platforms[index2].localPosition = localPosition);
		}
		if (index == 1)
		{
			float x = 180f * num2;
			Vector3 localPosition2 = platforms[index2].localPosition;
			float num4 = (localPosition2.x = x);
			Vector3 vector3 = (platforms[index2].localPosition = localPosition2);
			float y2 = num;
			Vector3 localPosition3 = platforms[index2].localPosition;
			float num5 = (localPosition3.y = y2);
			Vector3 vector5 = (platforms[index2].localPosition = localPosition3);
			float z = 200f * num2;
			Vector3 localPosition4 = platforms[index2].localPosition;
			float num6 = (localPosition4.z = z);
			Vector3 vector7 = (platforms[index2].localPosition = localPosition4);
		}
		if (index == 2)
		{
			float x2 = 420f * num2;
			Vector3 localPosition5 = platforms[index2].localPosition;
			float num7 = (localPosition5.x = x2);
			Vector3 vector9 = (platforms[index2].localPosition = localPosition5);
			float y3 = num - 50f;
			Vector3 localPosition6 = platforms[index2].localPosition;
			float num8 = (localPosition6.y = y3);
			Vector3 vector11 = (platforms[index2].localPosition = localPosition6);
			float z2 = 100f * num2;
			Vector3 localPosition7 = platforms[index2].localPosition;
			float num9 = (localPosition7.z = z2);
			Vector3 vector13 = (platforms[index2].localPosition = localPosition7);
		}
		if (index == 3)
		{
			float x3 = 450f * num2;
			Vector3 localPosition8 = platforms[index2].localPosition;
			float num10 = (localPosition8.x = x3);
			Vector3 vector15 = (platforms[index2].localPosition = localPosition8);
			float y4 = num - 100f;
			Vector3 localPosition9 = platforms[index2].localPosition;
			float num11 = (localPosition9.y = y4);
			Vector3 vector17 = (platforms[index2].localPosition = localPosition9);
			float z3 = -120f * num2;
			Vector3 localPosition10 = platforms[index2].localPosition;
			float num12 = (localPosition10.z = z3);
			Vector3 vector19 = (platforms[index2].localPosition = localPosition10);
		}
		if (index == 4)
		{
			float x4 = 250f * num2;
			Vector3 localPosition11 = platforms[index2].localPosition;
			float num13 = (localPosition11.x = x4);
			Vector3 vector21 = (platforms[index2].localPosition = localPosition11);
			float y5 = num - 150f;
			Vector3 localPosition12 = platforms[index2].localPosition;
			float num14 = (localPosition12.y = y5);
			Vector3 vector23 = (platforms[index2].localPosition = localPosition12);
			float z4 = -250f * num2;
			Vector3 localPosition13 = platforms[index2].localPosition;
			float num15 = (localPosition13.z = z4);
			Vector3 vector25 = (platforms[index2].localPosition = localPosition13);
		}
		if (index == 5)
		{
			float x5 = -100f * num2;
			Vector3 localPosition14 = platforms[index2].localPosition;
			float num16 = (localPosition14.x = x5);
			Vector3 vector27 = (platforms[index2].localPosition = localPosition14);
			float y6 = num - 200f;
			Vector3 localPosition15 = platforms[index2].localPosition;
			float num17 = (localPosition15.y = y6);
			Vector3 vector29 = (platforms[index2].localPosition = localPosition15);
			float z5 = -120f * num2;
			Vector3 localPosition16 = platforms[index2].localPosition;
			float num18 = (localPosition16.z = z5);
			Vector3 vector31 = (platforms[index2].localPosition = localPosition16);
		}
		(((UpgradesPlatform)platforms[index2].GetComponent(typeof(UpgradesPlatform))) as UpgradesPlatform).init(this, index, branch);
		gameObject = null;
	}

	public virtual IEnumerator OnBranchSelect(int index, int branchId, bool imm)
	{
		return new _0024OnBranchSelect_00241942(index, branchId, imm, this).GetEnumerator();
	}

	public virtual void ShowEvent(GameObject castObject)
	{
		if (!main.switchInProgress)
		{
			if (type == Type.Units)
			{
				StartCoroutine_Auto(main.RollUpMenuUnits());
			}
			if (type == Type.Towers)
			{
				StartCoroutine_Auto(main.RollUpMenuTowers());
			}
		}
	}

	public virtual void setPosition()
	{
		transform.localPosition = invokePos;
	}

	public virtual void slideOnStart()
	{
		Vector3 pos = startPosition;
		if (type == Type.Units)
		{
			transform.localPosition = new Vector3(-800f, -120f, 1000f);
		}
		if (type == Type.Towers)
		{
			transform.localPosition = new Vector3(800f, -120f, 1000f);
		}
		TweenPosition.Begin(gameObject, 1f, pos, UITweener.Method.EaseInOut);
		invokePos = pos;
		Invoke("setPosition", 1f);
	}

	public virtual void slideOnStop()
	{
		Vector3 pos = default(Vector3);
		transform.localPosition = startPosition;
		if (type == Type.Units)
		{
			pos = new Vector3(-800f, -120f, 1000f);
		}
		if (type == Type.Towers)
		{
			pos = new Vector3(800f, -120f, 1000f);
		}
		TweenPosition.Begin(gameObject, 1f, pos, UITweener.Method.EaseInOut);
		invokePos = pos;
		Invoke("setPosition", 1f);
	}

	public virtual void show()
	{
		StartCoroutine_Auto(show(imm: false));
	}

	public virtual IEnumerator show(bool imm)
	{
		return new _0024show_00241953(imm, this).GetEnumerator();
	}

	public virtual void hide()
	{
		StartCoroutine_Auto(hide(imm: false));
	}

	public virtual IEnumerator hide(bool imm)
	{
		return new _0024hide_00241965(imm, this).GetEnumerator();
	}
}
