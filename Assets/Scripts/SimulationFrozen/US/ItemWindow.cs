using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class ItemWindow : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024show_00241541 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal float _0024_0024933_00241542;

			internal Vector3 _0024_0024934_00241543;

			internal ItemWindow _0024self__00241544;

			public _0024(ItemWindow self_)
			{
				_0024self__00241544 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
				{
					_0024self__00241544.gameObject.SetActive(value: true);
					if (_0024self__00241544.softScale)
					{
						TweenScale.Begin(_0024self__00241544.gameObject, 0.2f, Vector3.one);
						TweenPosition.Begin(_0024self__00241544.gameObject, 0.2f, _0024self__00241544.position);
						goto IL_01ac;
					}
					_0024self__00241544.tr.localScale = Vector3.one;
					float num = (_0024_0024933_00241542 = (0f - ScreenExt.width) / 2f - _0024self__00241544.size.x);
					Vector3 vector = (_0024_0024934_00241543 = _0024self__00241544.tr.localPosition);
					float num2 = (_0024_0024934_00241543.x = _0024_0024933_00241542);
					Vector3 vector2 = (_0024self__00241544.tr.localPosition = _0024_0024934_00241543);
					result = (Yield(2, _0024self__00241544.StartCoroutine_Auto(_0024self__00241544.WaitForSecondsIgnore(0.3f))) ? 1 : 0);
					break;
				}
				case 2:
					_0024self__00241544.calcPosition();
					_0024self__00241544.tr.localPosition = new Vector3((0f - ScreenExt.width) / 2f - _0024self__00241544.size.x, 0f + _0024self__00241544.size.y / 2f, 0f);
					TweenPosition.Begin(_0024self__00241544.gameObject, 0.4f, _0024self__00241544.position);
					goto IL_01ac;
				case 1:
					{
						result = 0;
						break;
					}
					IL_01ac:
					_0024self__00241544.updateLight();
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal ItemWindow _0024self__00241545;

		public _0024show_00241541(ItemWindow self_)
		{
			_0024self__00241545 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241545);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hide_00241546 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal bool _0024immediate_00241547;

			internal ItemWindow _0024self__00241548;

			public _0024(bool immediate, ItemWindow self_)
			{
				_0024immediate_00241547 = immediate;
				_0024self__00241548 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024immediate_00241547)
					{
						_0024self__00241548.tr.localScale = Vector3.zero;
						if (_0024self__00241548.softScale)
						{
							_0024self__00241548.tr.localPosition = Vector3.zero;
						}
						else
						{
							_0024self__00241548.tr.localPosition = new Vector3(0f - _0024self__00241548.size.x, 0f + _0024self__00241548.size.y / 2f, 0f);
						}
					}
					else
					{
						if (!_0024self__00241548.softScale)
						{
							result = (Yield(2, _0024self__00241548.StartCoroutine_Auto(_0024self__00241548.WaitForSecondsIgnore(0.1f))) ? 1 : 0);
							break;
						}
						TweenPosition.Begin(_0024self__00241548.gameObject, 0.2f, Vector3.zero);
						TweenScale.Begin(_0024self__00241548.gameObject, 0.2f, Vector3.zero);
					}
					goto IL_01e1;
				case 2:
					_0024self__00241548.calcPosition();
					_0024self__00241548.tr.localPosition = _0024self__00241548.position;
					TweenPosition.Begin(_0024self__00241548.gameObject, 0.4f, new Vector3((0f - ScreenExt.width) / 2f - _0024self__00241548.size.x, 0f + _0024self__00241548.size.y / 2f, 0f));
					result = (Yield(3, _0024self__00241548.StartCoroutine_Auto(_0024self__00241548.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
					break;
				case 3:
					_0024self__00241548.tr.localScale = Vector3.zero;
					goto IL_01e1;
				case 1:
					{
						result = 0;
						break;
					}
					IL_01e1:
					_0024self__00241548.gameObject.SetActive(value: false);
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024immediate_00241549;

		internal ItemWindow _0024self__00241550;

		public _0024hide_00241546(bool immediate, ItemWindow self_)
		{
			_0024immediate_00241549 = immediate;
			_0024self__00241550 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024immediate_00241549, _0024self__00241550);
		}
	}

	public int side;

	public int index;

	public ItemsWindow itemsWindow;

	public UISprite uiLight;

	public UISprite uiLightSource;

	public bool cacheSize;

	private bool cachedSize;

	private Vector2 _size;

	public bool softScale;

	private Vector3 position;

	private Transform tr;

	private Vector2 size
	{
		get
		{
			Vector2 result;
			if (cachedSize && cacheSize)
			{
				result = _size;
			}
			else
			{
				_size = NGUIMath.CalculateRelativeWidgetBounds(tr).size;
				cachedSize = true;
				result = _size;
			}
			return result;
		}
	}

	public ItemWindow()
	{
		cacheSize = true;
		softScale = true;
	}

	public virtual void afterInit()
	{
		gameObject.SetActive(value: false);
	}

	public virtual void init()
	{
		if (!tr)
		{
			if (uiLight != null)
			{
				uiLight.gameObject.SetActive(value: false);
			}
			tr = transform;
			_size = size;
			if (uiLight != null)
			{
				uiLight.gameObject.SetActive(value: true);
			}
		}
	}

	public virtual void OnDo(GameObject castObject)
	{
		StorageBranch storageBranch = ((StorageBranch)castObject.GetComponent(typeof(StorageBranch))) as StorageBranch;
		if ((bool)storageBranch)
		{
			itemsWindow.OnDo(storageBranch);
		}
	}

	public virtual void OnDoSell(GameObject castObject)
	{
		StorageBranch storageBranch = ((StorageBranch)castObject.GetComponent(typeof(StorageBranch))) as StorageBranch;
		if ((bool)storageBranch)
		{
			itemsWindow.OnDoSell(storageBranch);
		}
	}

	public virtual void OnBuildUnit(GameObject castObject)
	{
		StorageBranch storageBranch = ((StorageBranch)castObject.GetComponent(typeof(StorageBranch))) as StorageBranch;
		if ((bool)storageBranch)
		{
			itemsWindow.OnBuildUnit(storageBranch);
		}
	}

	public virtual void ShowFullInfo(GameObject castObject)
	{
	}

	public virtual IEnumerator show()
	{
		return new _0024show_00241541(this).GetEnumerator();
	}

	public virtual IEnumerator hide(bool immediate)
	{
		return new _0024hide_00241546(immediate, this).GetEnumerator();
	}

	public virtual void updateLight()
	{
		if (uiLight == null || uiLightSource == null)
		{
			return;
		}
		bool flag = (((GateButton)GetComponent(typeof(GateButton))) as GateButton).isActive();
		if (index != 1)
		{
			return;
		}
		uiLight.enabled = true;
		if (side == 0)
		{
			uiLight.transform.localRotation = Quaternion.Euler(0f, 0f, 0f);
		}
		else
		{
			uiLight.transform.localRotation = Quaternion.Euler(180f, 0f, 0f);
		}
		if (flag)
		{
			if (uiLightSource.spriteName == "towersBackRed")
			{
				uiLight.color = Color.red;
			}
			if (uiLightSource.spriteName == "towersBackGreen")
			{
				uiLight.color = Color.green;
			}
		}
		if (!flag)
		{
			uiLight.color = Color.white;
		}
		TweenPosition.Begin(uiLight.gameObject, 0.1f, Vector3.zero - position);
	}

	public virtual void calcPosition()
	{
		Vector2 vector = default(Vector2);
		int num = index;
		vector = ((num == -1) ? ((!softScale) ? new Vector2((0f - ScreenExt.width) / 2f, 0f + size.y / 2f) : new Vector2(0f - size.x - size.x / 7f, 0f)) : ((side != 0) ? new Vector2((float)num * (size.x / 7f), (float)(-num) * size.y) : new Vector2((float)num * (size.x / 7f), (float)num * size.y)));
		position = vector;
	}
}
