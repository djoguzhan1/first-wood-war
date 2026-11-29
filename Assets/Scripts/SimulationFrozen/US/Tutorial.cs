using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class Tutorial : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_onLoadBegin_00241381 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal int _0024playerId_00241382;

			internal Component[] _0024items_00241383;

			internal Tutorial _0024self__00241384;

			public _0024(Tutorial self_)
			{
				_0024self__00241384 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					result = (YieldDefault(3) ? 1 : 0);
					break;
				case 3:
					if (!(instance == null))
					{
						_0024playerId_00241382 = 1;
						playerMain = Players.getMain(_0024playerId_00241382);
						buildingMain = playerMain.getBuildingMain();
						mainWindow = Windows.createWindow(_0024self__00241384.windowType, new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(_0024self__00241384.onEvent)));
						mainWindow.lockBackground();
						mainWindow.setBackgroundInactive();
						mainWindow.show();
						tutorialMain = GameObject.FindWithTag("TutorialMain");
						_0024items_00241383 = tutorialMain.GetComponents(typeof(TutorialItem));
						indexCount = _0024items_00241383.Length;
						if (_0024self__00241384.startOnAwake)
						{
							result = (YieldDefault(4) ? 1 : 0);
							break;
						}
					}
					goto case 1;
				case 4:
					result = (YieldDefault(5) ? 1 : 0);
					break;
				case 5:
					_0024self__00241384.StartCoroutine_Auto(_0024self__00241384.startTutorial());
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Tutorial _0024self__00241385;

		public _0024_onLoadBegin_00241381(Tutorial self_)
		{
			_0024self__00241385 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241385);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024startTutorial_00241386 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal TutorialItem _0024item_00241387;

			internal Tutorial _0024self__00241388;

			public _0024(Tutorial self_)
			{
				_0024self__00241388 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					App.mainCameraMovement.endVideoView();
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					result = (YieldDefault(3) ? 1 : 0);
					break;
				case 3:
					App.playGame();
					App.pauseCamera();
					_0024item_00241387 = FindItem(_0024self__00241388.startIndex);
					if (_0024item_00241387 != null)
					{
						ShowItem(_0024item_00241387);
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

		internal Tutorial _0024self__00241389;

		public _0024startTutorial_00241386(Tutorial self_)
		{
			_0024self__00241389 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241389);
		}
	}

	[NonSerialized]
	public static int indexCount;

	public int startIndex;

	public bool startOnAwake;

	public string tutorialKey;

	public Windows.Type windowType;

	[NonSerialized]
	private static GameObject tutorialMain;

	[NonSerialized]
	public static TutorialItem lastItem;

	[NonSerialized]
	public static Window mainWindow;

	[NonSerialized]
	public static PlayerMain playerMain;

	[NonSerialized]
	public static BuildingMain buildingMain;

	[NonSerialized]
	public static Tutorial instance;

	public Tutorial()
	{
		tutorialKey = string.Empty;
		windowType = Windows.Type.Tutorial;
	}

	public virtual void Awake()
	{
		instance = null;
		if (PlayerPrefsExt.GetInt("LevelDifficulty", 0) <= 0 && PlayerPrefsExt.GetInt(tutorialKey, 0) != 1)
		{
			instance = this;
		}
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoadBegin += OnLoadBegin;
		GlobalEventsExt.OnFirstLoad += OnFirstLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoadBegin -= OnLoadBegin;
		GlobalEventsExt.OnFirstLoad -= OnFirstLoad;
	}

	public static void AddWood(int value)
	{
		buildingMain.playerMain.resources.mining(new PlayerResources(value, 0, 0, 0, 0));
	}

	public static TutorialItem FindItem(int index)
	{
		Component component = null;
		TutorialItem tutorialItem = null;
		Component[] components = tutorialMain.GetComponents(typeof(TutorialItem));
		IEnumerator enumerator = components.GetEnumerator();
		object result;
		while (true)
		{
			if (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is Component))
				{
					obj = RuntimeServices.Coerce(obj, typeof(Component));
				}
				component = (Component)obj;
				if ((component as TutorialItem).index == index)
				{
					result = component as TutorialItem;
					break;
				}
				continue;
			}
			object obj2 = null;
			object[] array = (TutorialItem[])UnityEngine.Object.FindObjectsOfType(typeof(TutorialItem));
			IEnumerator enumerator2 = array.GetEnumerator();
			while (true)
			{
				if (enumerator2.MoveNext())
				{
					obj2 = enumerator2.Current;
					if (!RuntimeServices.EqualityOperator(obj2, null))
					{
						tutorialItem = obj2 as TutorialItem;
						if (tutorialItem != null && tutorialItem.index == index)
						{
							result = tutorialItem;
							break;
						}
					}
					continue;
				}
				result = null;
				break;
			}
			break;
		}
		return (TutorialItem)result;
	}

	public static TutorialItem FindNext(int currentItem)
	{
		int index = currentItem + 1;
		return FindItem(index);
	}

	public static TutorialItem FindNext(TutorialItem currentItem)
	{
		int index = currentItem.index + 1;
		return FindItem(index);
	}

	public static TutorialItem FindPrev(int currentItem)
	{
		int index = currentItem - 1;
		return FindItem(index);
	}

	public static TutorialItem FindPrev(TutorialItem currentItem)
	{
		int index = currentItem.index - 1;
		return FindItem(index);
	}

	public static int AddItem(GameObject go)
	{
		TutorialItem tutorialItem = ((TutorialItem)go.AddComponent(typeof(TutorialItem))) as TutorialItem;
		tutorialItem.Init();
		return tutorialItem.index;
	}

	public static int AllocateNewId()
	{
		indexCount++;
		return indexCount;
	}

	public virtual void OnFirstLoad()
	{
		if (!(instance == null))
		{
			ComputerBotMain.instance.Stop();
		}
	}

	public virtual void OnLoadBegin()
	{
		StartCoroutine(_onLoadBegin());
	}

	private IEnumerator _onLoadBegin()
	{
		return new _0024_onLoadBegin_00241381(this).GetEnumerator();
	}

	private void endTutorial()
	{
		ComputerBotMain.instance.playerMain.resources.wood = 0;
		ComputerBotMain.instance.buildingMain.buildingUnits[0].unitDataBranchTop.unitCount[ComputerBotMain.instance.playerMain.playerId - 1] = 8;
		ComputerBotMain.instance.buildingMain.buildingUnits[1].unitDataBranchTop.unitCount[ComputerBotMain.instance.playerMain.playerId - 1] = 7;
		ComputerBotMain.instance.Play();
		App.playGame();
		App.playCamera();
		App.normalView();
		mainWindow.hide();
		instance = null;
		PlayerPrefsExt.SetInt(tutorialKey, 1);
	}

	private IEnumerator startTutorial()
	{
		return new _0024startTutorial_00241386(this).GetEnumerator();
	}

	public virtual void onEvent(Window window, string buttonName)
	{
		if (buttonName == "continue")
		{
			ShowNextItem();
		}
		if (buttonName == "cancel")
		{
			instance.endTutorial();
			Analytics.logEvent("Tutorial", new Hash { 
			{
				"Level",
				string.Empty + PlayerPrefsExt.GetInt("LastLevel", 0)
			} });
		}
	}

	public static TutorialVideoViewItem FindVideoTag(string tagItem)
	{
		GameObject gameObject = GameObject.FindWithTag("VideoTags") as GameObject;
		int num;
		Component[] componentsInChildren;
		if (gameObject != null)
		{
			num = 0;
			componentsInChildren = gameObject.GetComponentsInChildren(typeof(TutorialVideoViewItem));
			int length = componentsInChildren.Length;
			while (num < length)
			{
				if (!(((TutorialVideoViewItem)componentsInChildren[num]).tagItem == tagItem))
				{
					num++;
					continue;
				}
				goto IL_0054;
			}
		}
		object result = null;
		goto IL_006e;
		IL_006e:
		return (TutorialVideoViewItem)result;
		IL_0054:
		result = (TutorialVideoViewItem)componentsInChildren[num];
		goto IL_006e;
	}

	public static void ShowNextItem()
	{
		if (!(instance == null))
		{
			TutorialItem tutorialItem = FindNext(lastItem);
			if (tutorialItem == null)
			{
				instance.endTutorial();
			}
			else
			{
				ShowItem(tutorialItem);
			}
		}
	}

	public static void ShowPrevItem()
	{
		if (!(instance == null))
		{
			TutorialItem tutorialItem = FindPrev(lastItem);
			if (tutorialItem != null)
			{
				ShowItem(tutorialItem);
			}
		}
	}

	public static void ShowItem(TutorialItem item)
	{
		if (!(instance == null) && !(item == null) && item.enabled)
		{
			if (lastItem != null)
			{
				lastItem.hide();
			}
			item.show();
			lastItem = item;
		}
	}
}
