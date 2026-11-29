using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class MenuContents : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024Start_00242226 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal MenuContents _0024self__00242227;

			public _0024(MenuContents self_)
			{
				_0024self__00242227 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(2f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00242227.toIndex = -1;
					_0024self__00242227.prevIndex = -1;
					if (_0024self__00242227.defaultButton != null)
					{
						_0024self__00242227.StartCoroutine_Auto(_0024self__00242227.slideTo(_0024self__00242227.defaultButton));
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

		internal MenuContents _0024self__00242228;

		public _0024Start_00242226(MenuContents self_)
		{
			_0024self__00242228 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00242228);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024slideTo_00242229 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal StorageInt _0024stInt_00242230;

			internal UIWidget _0024back_00242231;

			internal UISlicedSprite _0024button_00242232;

			internal float _0024_00241092_00242233;

			internal Color _0024_00241093_00242234;

			internal int _0024_00241094_00242235;

			internal Color _0024_00241095_00242236;

			internal GameObject _0024obj_00242237;

			internal MenuContents _0024self__00242238;

			public _0024(GameObject obj, MenuContents self_)
			{
				_0024obj_00242237 = obj;
				_0024self__00242238 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
				{
					_0024stInt_00242230 = ((StorageInt)_0024obj_00242237.GetComponent(typeof(StorageInt))) as StorageInt;
					if (!(_0024stInt_00242230 != null))
					{
						goto IL_02fd;
					}
					if (_0024stInt_00242230.value == _0024self__00242238.prevIndex || _0024stInt_00242230.value == _0024self__00242238.toIndex || _0024self__00242238.slideProcessing)
					{
						goto case 1;
					}
					_0024self__00242238.slideProcessing = true;
					_0024self__00242238.toIndex = _0024stInt_00242230.value;
					_0024back_00242231 = null;
					_0024button_00242232 = null;
					if ((bool)_0024self__00242238.prevObj)
					{
						_0024back_00242231 = ((UIWidget)_0024self__00242238.prevObj.transform.parent.Find("Label").GetComponent(typeof(UIWidget))) as UIWidget;
						float num = (_0024_00241092_00242233 = 0.75f);
						Color color = (_0024_00241093_00242234 = _0024back_00242231.color);
						float num2 = (_0024_00241093_00242234.a = _0024_00241092_00242233);
						Color color2 = (_0024back_00242231.color = _0024_00241093_00242234);
						_0024button_00242232 = ((UISlicedSprite)_0024self__00242238.prevObj.transform.parent.Find("Button").GetComponent(typeof(UISlicedSprite))) as UISlicedSprite;
						_0024button_00242232.spriteName = "empty";
					}
					_0024back_00242231 = ((UIWidget)_0024obj_00242237.transform.parent.Find("Label").GetComponent(typeof(UIWidget))) as UIWidget;
					int num3 = (_0024_00241094_00242235 = 1);
					Color color4 = (_0024_00241095_00242236 = _0024back_00242231.color);
					float num4 = (_0024_00241095_00242236.a = _0024_00241094_00242235);
					Color color5 = (_0024back_00242231.color = _0024_00241095_00242236);
					_0024button_00242232 = ((UISlicedSprite)_0024obj_00242237.transform.parent.Find("Button").GetComponent(typeof(UISlicedSprite))) as UISlicedSprite;
					_0024button_00242232.spriteName = "action";
					result = (Yield(2, _0024self__00242238.StartCoroutine_Auto(_0024self__00242238.slideTo(_0024stInt_00242230.value, _0024obj_00242237))) ? 1 : 0);
					break;
				}
				case 2:
					_0024self__00242238.prevObj = _0024obj_00242237;
					_0024self__00242238.prevIndex = _0024stInt_00242230.value;
					_0024self__00242238.slideProcessing = false;
					goto IL_02fd;
				case 1:
					{
						result = 0;
						break;
					}
					IL_02fd:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024obj_00242239;

		internal MenuContents _0024self__00242240;

		public _0024slideTo_00242229(GameObject obj, MenuContents self_)
		{
			_0024obj_00242239 = obj;
			_0024self__00242240 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024obj_00242239, _0024self__00242240);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024slideTo_00242241 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal EventSendMessage _0024evt_00242242;

			internal int _0024index_00242243;

			internal GameObject _0024obj_00242244;

			internal MenuContents _0024self__00242245;

			public _0024(int index, GameObject obj, MenuContents self_)
			{
				_0024index_00242243 = index;
				_0024obj_00242244 = obj;
				_0024self__00242245 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00242245.prevIndex > 0)
					{
						result = (Yield(2, _0024self__00242245.StartCoroutine_Auto((((UIPanelController)_0024self__00242245.transform.Find("Content" + _0024self__00242245.prevIndex).GetComponent(typeof(UIPanelController))) as UIPanelController).SetInactive())) ? 1 : 0);
						break;
					}
					goto case 2;
				case 2:
					if ((bool)_0024self__00242245.transform.Find("Content" + _0024index_00242243))
					{
						result = (Yield(3, _0024self__00242245.StartCoroutine_Auto((((UIPanelController)_0024self__00242245.transform.Find("Content" + _0024index_00242243).GetComponent(typeof(UIPanelController))) as UIPanelController).SetActive())) ? 1 : 0);
						break;
					}
					goto case 3;
				case 3:
					_0024evt_00242242 = ((EventSendMessage)_0024obj_00242244.GetComponent(typeof(EventSendMessage))) as EventSendMessage;
					if ((bool)_0024evt_00242242 && _0024evt_00242242.phase == EventSendMessagePhase.Manual)
					{
						_0024evt_00242242.call(Vector3.zero);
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

		internal int _0024index_00242246;

		internal GameObject _0024obj_00242247;

		internal MenuContents _0024self__00242248;

		public _0024slideTo_00242241(int index, GameObject obj, MenuContents self_)
		{
			_0024index_00242246 = index;
			_0024obj_00242247 = obj;
			_0024self__00242248 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024index_00242246, _0024obj_00242247, _0024self__00242248);
		}
	}

	public GameObject defaultButton;

	private GameObject prevObj;

	private int prevIndex;

	private int toIndex;

	private bool slideProcessing;

	public virtual IEnumerator Start()
	{
		return new _0024Start_00242226(this).GetEnumerator();
	}

	public virtual void Update()
	{
		if (Input.GetKeyUp(KeyCode.Escape))
		{
			if (toIndex == 1)
			{
				App.Quit();
			}
			else if (defaultButton != null)
			{
				StartCoroutine_Auto(slideTo(defaultButton));
			}
		}
	}

	public virtual IEnumerator slideTo(GameObject obj)
	{
		return new _0024slideTo_00242229(obj, this).GetEnumerator();
	}

	public virtual IEnumerator slideTo(int index, GameObject obj)
	{
		return new _0024slideTo_00242241(index, obj, this).GetEnumerator();
	}
}
