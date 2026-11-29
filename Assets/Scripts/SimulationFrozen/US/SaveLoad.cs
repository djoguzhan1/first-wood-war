using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using MEService;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class SaveLoad : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024LoadGameSlot_00241296 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024slotIndex_00241297;

			internal SaveLoad _0024self__00241298;

			public _0024(int slotIndex, SaveLoad self_)
			{
				_0024slotIndex_00241297 = slotIndex;
				_0024self__00241298 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Debug.LogError("INDEX :: " + _0024slotIndex_00241297);
					PlayerPrefsExt.SetInt("SaveLoad.currentSlot", _0024slotIndex_00241297, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent, PlayerPrefsExt.SlotType.SaveWithoutSlot);
					if (_0024self__00241298.loadGameMessage != null)
					{
						Transition.play(TransitionStyle.Fade, 1f, autoDestruct: true);
						result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
						break;
					}
					goto IL_008c;
				case 2:
					_0024self__00241298.loadGameMessage.Send();
					goto IL_008c;
				case 1:
					{
						result = 0;
						break;
					}
					IL_008c:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024slotIndex_00241299;

		internal SaveLoad _0024self__00241300;

		public _0024LoadGameSlot_00241296(int slotIndex, SaveLoad self_)
		{
			_0024slotIndex_00241299 = slotIndex;
			_0024self__00241300 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024slotIndex_00241299, _0024self__00241300);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnShow_00241301 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal SaveLoadSlot _0024slot_00241302;

			internal int _0024currentSlot_00241303;

			internal Dictionary<int, User.Slot> _0024slots_00241304;

			internal int _0024listCount_00241305;

			internal GameObject _0024slotGo_00241306;

			internal bool _0024enabledSlot_00241307;

			internal KeyValuePair<int, User.Slot> _0024slotItem_00241308;

			internal UIDragPanelContents _0024pContents_00241309;

			internal IEnumerator _0024_0024iterator_0024177_00241310;

			internal BoxCollider _0024bCol_00241311;

			internal float _0024_0024879_00241312;

			internal Vector3 _0024_0024880_00241313;

			internal IEnumerator _0024_0024iterator_00241110_00241314;

			internal Window _0024window_00241315;

			internal SaveLoad _0024self__00241316;

			public _0024(Window window, SaveLoad self_)
			{
				_0024window_00241315 = window;
				_0024self__00241316 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024slot_00241302 = null;
					_0024_0024iterator_00241110_00241314 = _0024self__00241316.GetComponentsInChildren(typeof(SaveLoadSlot), includeInactive: true).GetEnumerator();
					while (_0024_0024iterator_00241110_00241314.MoveNext())
					{
						object obj = _0024_0024iterator_00241110_00241314.Current;
						if (!(obj is SaveLoadSlot))
						{
							obj = RuntimeServices.Coerce(obj, typeof(SaveLoadSlot));
						}
						_0024slot_00241302 = (SaveLoadSlot)obj;
						UnityEngine.Object.Destroy(_0024slot_00241302.gameObject);
					}
					_0024currentSlot_00241303 = PlayerPrefsExt.GetInt("SaveLoad.currentSlot", 0, PlayerPrefsExt.SlotType.LoadWithoutSlot);
					_0024slots_00241304 = Service.user.slots.getSlots();
					_0024listCount_00241305 = 0;
					_0024slotGo_00241306 = null;
					_0024enabledSlot_00241307 = true;
					if (_0024slots_00241304.Count == 0)
					{
						if (_0024self__00241316.autoEvents && _0024self__00241316.createGameMessage != null)
						{
							_0024window_00241315.hide();
							_0024self__00241316.createGameMessage.Send();
						}
						goto case 1;
					}
					_0024_0024iterator_0024177_00241310 = UnityRuntimeServices.GetEnumerator(_0024slots_00241304);
					while (_0024_0024iterator_0024177_00241310.MoveNext())
					{
						_0024slotItem_00241308 = (KeyValuePair<int, User.Slot>)_0024_0024iterator_0024177_00241310.Current;
						_0024enabledSlot_00241307 = true;
						if (!_0024self__00241316.includeCurrent && _0024listCount_00241305 == _0024currentSlot_00241303)
						{
							_0024enabledSlot_00241307 = false;
						}
						_0024slotGo_00241306 = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/SaveSlot") as GameObject)) as GameObject;
						_0024slotGo_00241306.transform.parent = _0024self__00241316.transform;
						_0024slotGo_00241306.name = "Slot" + _0024slotItem_00241308.Key.ToString("00");
						UnityRuntimeServices.Update(_0024_0024iterator_0024177_00241310, _0024slotItem_00241308);
						_0024slot_00241302 = ((SaveLoadSlot)_0024slotGo_00241306.GetComponent(typeof(SaveLoadSlot))) as SaveLoadSlot;
						_0024slot_00241302.slotIndex = _0024listCount_00241305;
						_0024slot_00241302.main = _0024self__00241316;
						_0024slot_00241302.update();
						_0024slot_00241302.setEnabled(_0024enabledSlot_00241307);
						if (_0024self__00241316.draggablePanel != null)
						{
							_0024pContents_00241309 = ((UIDragPanelContents)_0024slotGo_00241306.GetComponent(typeof(UIDragPanelContents))) as UIDragPanelContents;
							if (_0024pContents_00241309 != null)
							{
								_0024pContents_00241309.draggablePanel = _0024self__00241316.draggablePanel;
							}
							_0024pContents_00241309 = null;
						}
						_0024slotGo_00241306.transform.localScale = Vector3.one;
						_0024slotGo_00241306.transform.localPosition = Vector3.zero;
						_0024slot_00241302 = null;
						_0024slotGo_00241306 = null;
						_0024listCount_00241305++;
					}
					if (_0024self__00241316.noGames != null)
					{
						if (_0024listCount_00241305 <= 1)
						{
							_0024self__00241316.noGames.SetActive(value: true);
							_0024self__00241316.gameObject.SetActive(value: false);
						}
						else
						{
							_0024self__00241316.noGames.SetActive(value: false);
							_0024self__00241316.gameObject.SetActive(value: true);
						}
					}
					if (_0024self__00241316.uiTable != null)
					{
						_0024self__00241316.uiTable.Start();
					}
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
				{
					NGUITools.AddWidgetCollider(_0024self__00241316.gameObject);
					_0024bCol_00241311 = ((BoxCollider)_0024self__00241316.GetComponent(typeof(BoxCollider))) as BoxCollider;
					float num = (_0024_0024879_00241312 = 10f);
					Vector3 vector = (_0024_0024880_00241313 = _0024bCol_00241311.center);
					float num2 = (_0024_0024880_00241313.z = _0024_0024879_00241312);
					Vector3 vector2 = (_0024bCol_00241311.center = _0024_0024880_00241313);
					_0024bCol_00241311 = null;
					YieldDefault(1);
					goto case 1;
				}
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Window _0024window_00241317;

		internal SaveLoad _0024self__00241318;

		public _0024OnShow_00241301(Window window, SaveLoad self_)
		{
			_0024window_00241317 = window;
			_0024self__00241318 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024window_00241317, _0024self__00241318);
		}
	}

	public bool includeCurrent;

	public bool autoEvents;

	public UIButtonMessage createGameMessage;

	public UIButtonMessage loadGameMessage;

	public UIDraggablePanel draggablePanel;

	public GameObject noGames;

	private UITable uiTable;

	public SaveLoad()
	{
		includeCurrent = true;
		autoEvents = true;
	}

	public virtual void Awake()
	{
		uiTable = ((UITable)GetComponent(typeof(UITable))) as UITable;
	}

	public virtual IEnumerator LoadGameSlot(int slotIndex)
	{
		return new _0024LoadGameSlot_00241296(slotIndex, this).GetEnumerator();
	}

	public virtual IEnumerator OnShow(Window window)
	{
		return new _0024OnShow_00241301(window, this).GetEnumerator();
	}
}
