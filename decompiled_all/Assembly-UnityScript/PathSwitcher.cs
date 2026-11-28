using System;
using System.Collections;
using System.Collections.Generic;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
[ExecuteInEditMode]
public class PathSwitcher : NS
{
	public Transform switcherHead;

	public Transform uiSprite;

	public Transform[] switcherPaths;

	public UIFilledSprite[] switcherPathsUI;

	public UIFilledSprite[] switcherPathsCheckedUI;

	public int[] switcherPathsPrior;

	public float[] switcherPathsBotK;

	public PathSwitcherPoints[] switcherPoints;

	public int switcherValue;

	public int id;

	public int playerId;

	public bool reverse;

	private Transform switcherHandler;

	public bool disabled;

	private float calcSwitcherWayOutput;

	private float calcSwitcherWayCheckTime;

	private float calcSwitcherWayTime;

	public PathSwitcher()
	{
		switcherValue = -1;
		calcSwitcherWayCheckTime = 3f;
		calcSwitcherWayTime = 3f;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLateLoad += OnLateLoad;
		int i = 0;
		Transform[] array = switcherPaths;
		for (int length = array.Length; i < length; i++)
		{
			array[i].gameObject.layer = 0;
		}
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
	}

	public virtual void OnLateLoad()
	{
		switcherPathsUI = new UIFilledSprite[switcherPaths.Length];
		switcherPathsCheckedUI = new UIFilledSprite[switcherPaths.Length];
		if (!App.isMe(playerId))
		{
			int i = 0;
			Component[] componentsInChildren = GetComponentsInChildren(typeof(Renderer));
			for (int length = componentsInChildren.Length; i < length; i++)
			{
				((Renderer)componentsInChildren[i]).enabled = false;
			}
			int j = 0;
			Component[] componentsInChildren2 = GetComponentsInChildren(typeof(BoxCollider));
			for (int length2 = componentsInChildren2.Length; j < length2; j++)
			{
				((BoxCollider)componentsInChildren2[j]).enabled = false;
			}
			if ((bool)uiSprite)
			{
				(((UISprite)uiSprite.GetComponent(typeof(UISprite))) as UISprite).spriteName = "empty";
			}
			int k = 0;
			Transform[] array = switcherPaths;
			for (int length3 = array.Length; k < length3; k++)
			{
				BoxCollider boxCollider = ((BoxCollider)array[k].GetComponent(typeof(BoxCollider))) as BoxCollider;
				boxCollider.enabled = false;
			}
		}
		else
		{
			int num = 0;
			float x = -90f;
			int l = 0;
			Transform[] array2 = switcherPaths;
			for (int length4 = array2.Length; l < length4; l++)
			{
				GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/Path/SwitcherSpriteValue") as GameObject, array2[l].position, Quaternion.Euler(array2[l].rotation.eulerAngles + new Vector3(x, 0f, 0f)))) as GameObject;
				gameObject.transform.parent = App.barsPanel;
				GameObject gameObject2 = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/Path/SwitcherSpriteValueChecked") as GameObject, array2[l].position, Quaternion.Euler(array2[l].rotation.eulerAngles + new Vector3(x, 0f, 0f)))) as GameObject;
				gameObject2.transform.parent = App.barsPanel;
				switcherPathsUI[num] = ((UIFilledSprite)gameObject.GetComponent(typeof(UIFilledSprite))) as UIFilledSprite;
				switcherPathsCheckedUI[num] = ((UIFilledSprite)gameObject2.GetComponent(typeof(UIFilledSprite))) as UIFilledSprite;
				switcherPathsUI[num].depth = Minimap.switchersDepth;
				switcherPathsCheckedUI[num].depth = Minimap.switchersCheckedDepth;
				gameObject.transform.localScale = new Vector3(8f, 20f, 1f);
				gameObject2.transform.localScale = new Vector3(8f, 20f, 1f);
				gameObject = null;
				gameObject2 = null;
				num++;
			}
		}
		changeSwitch();
		if (disabled)
		{
			switchElement(0);
			disableSwitcherFor(playerId);
		}
	}

	public virtual void convertToPrior(float[] prior)
	{
		int[] arr = new int[switcherPaths.Length];
		if (prior.Length != 0)
		{
			int num = 0;
			int num2 = 0;
			int num3 = 0;
			float num4 = float.MinValue;
			int num5 = 0;
			bool flag = false;
			object obj = prior.Clone();
			if (!(obj is float[]))
			{
				obj = RuntimeServices.Coerce(obj, typeof(float[]));
			}
			float[] sourceArr = (float[])obj;
			System.Array.Sort(prior);
			num5 = 2;
			for (num3 = 0; num3 < prior.Length; num3++)
			{
				if (!(prior[num3] >= 100f))
				{
					num5 = 3;
					flag = true;
				}
				if (!(prior[num3] >= 0f))
				{
					num5 = 4;
					flag = true;
				}
				if (flag)
				{
					break;
				}
			}
			num = 0;
			num2 = 0;
			for (num3 = 0; num3 < prior.Length; num3++)
			{
				if (!(prior[num3] <= num4))
				{
					num = ((num == 0) ? 1 : (num + num5 * 10));
				}
				arr = setPriorValue(prior[num3], sourceArr, arr, num);
				num4 = prior[num3];
			}
		}
		switcherPathsPrior = arr;
	}

	private int[] setPriorValue(float value, float[] sourceArr, int[] arr, int k)
	{
		for (int i = 0; i < sourceArr.Length; i++)
		{
			if (sourceArr[i] == value)
			{
				arr[i] = k;
			}
		}
		return arr;
	}

	public virtual void recalcSwitcherK(VillageMain myCastle, List<UnitCommon> enemyUnits, List<UnitCommon> myUnits)
	{
		float[] array = new float[switcherPaths.Length];
		int num = 0;
		int i = 0;
		Transform[] array2 = switcherPaths;
		for (int length = array2.Length; i < length; i++)
		{
			array[num] = calcSwitcherWay(myCastle, enemyUnits, myUnits, num);
			num++;
		}
		switcherPathsBotK = array;
	}

	public virtual float getKBotValues()
	{
		float num = 0f;
		int i = 0;
		float[] array = switcherPathsBotK;
		for (int length = array.Length; i < length; i++)
		{
			num += array[i];
		}
		return num;
	}

	private float calcSwitcherWay(VillageMain myCastle, List<UnitCommon> enemyUnits, List<UnitCommon> myUnits, int wayIndex)
	{
		float num = 0f;
		calcSwitcherWayTime += Time.deltaTime;
		float result;
		if (!(calcSwitcherWayTime > calcSwitcherWayCheckTime))
		{
			result = calcSwitcherWayOutput;
		}
		else
		{
			calcSwitcherWayTime = 0f;
			PathSwitcher pathSwitcher = null;
			VillageMain villageMain = null;
			float num2 = 0f;
			float num3 = 0f;
			float num4 = 0f;
			float num5 = 0f;
			float num6 = 0f;
			float num7 = 0f;
			UnitMain unitMain = null;
			UnitCommon unitCommon = null;
			int i = 0;
			PathPoint[] points = switcherPoints[wayIndex].points;
			for (int length = points.Length; i < length; i++)
			{
				IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(myUnits);
				while (enumerator.MoveNext())
				{
					object obj = enumerator.Current;
					if (!(obj is UnitMain))
					{
						obj = RuntimeServices.Coerce(obj, typeof(UnitMain));
					}
					unitMain = (UnitMain)obj;
					if (unitMain.unitMover.search.currentPathPoint == points[i])
					{
						num2 += unitMain.unit.health.lifes;
						UnityRuntimeServices.Update(enumerator, unitMain);
						num2 += unitMain.unit.damage.from;
						UnityRuntimeServices.Update(enumerator, unitMain);
					}
				}
				IEnumerator enumerator2 = UnityRuntimeServices.GetEnumerator(enemyUnits);
				while (enumerator2.MoveNext())
				{
					object obj2 = enumerator2.Current;
					if (!(obj2 is UnitMain))
					{
						obj2 = RuntimeServices.Coerce(obj2, typeof(UnitMain));
					}
					unitMain = (UnitMain)obj2;
					if (unitMain.unitMover.search.currentPathPoint == points[i])
					{
						num3 += unitMain.unit.health.lifes;
						UnityRuntimeServices.Update(enumerator2, unitMain);
						num3 += unitMain.unit.damage.from;
						UnityRuntimeServices.Update(enumerator2, unitMain);
					}
				}
				if (points[i].switcher != null)
				{
					pathSwitcher = ((PathSwitcher)points[i].switcher.GetComponent(typeof(PathSwitcher))) as PathSwitcher;
					if (pathSwitcher != null && pathSwitcher != this && pathSwitcher.playerId == playerId)
					{
						num6 += pathSwitcher.getKBotValues();
					}
				}
				if (points[i].village != null)
				{
					villageMain = ((VillageMain)points[i].village.GetComponent(typeof(VillageMain))) as VillageMain;
					if (villageMain.playerId == playerId || villageMain.miningTime == 0f)
					{
						num4 += (float)(villageMain.level * 1500);
					}
					else
					{
						num5 += (float)villageMain.level * calcDistanceK(villageMain.transform, myCastle.transform);
					}
					villageMain = null;
				}
				num7 += points[i].botPointK;
			}
			result = (calcSwitcherWayOutput = num3 - num2 + num4 + num5 + num6 + num7);
		}
		return result;
	}

	private float calcDistanceK(Transform target, Transform myCastle)
	{
		return Vector3.Distance(Players.castle1.transform.position, Players.castle2.transform.position) - Vector3.Distance(target.position, myCastle.position);
	}

	public virtual void startSwitch()
	{
		showVisualValues();
	}

	public virtual void showVisualValues()
	{
		if (disabled)
		{
			return;
		}
		UIFilledSprite uIFilledSprite = null;
		int num = 0;
		num = 0;
		IEnumerator enumerator = switcherPathsCheckedUI.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UIFilledSprite))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UIFilledSprite));
			}
			uIFilledSprite = (UIFilledSprite)obj;
			if (uIFilledSprite != null)
			{
				if (num == switcherValue)
				{
					uIFilledSprite.fillAmount = 1f;
				}
				else
				{
					uIFilledSprite.fillAmount = 0f;
				}
			}
			num++;
		}
	}

	public virtual void disableSwitcherFor(int playerId)
	{
		disabled = true;
		if (Players.isBot(this.playerId) || this.playerId != playerId)
		{
			return;
		}
		UIFilledSprite uIFilledSprite = null;
		IEnumerator enumerator = switcherPathsUI.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UIFilledSprite))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UIFilledSprite));
			}
			uIFilledSprite = (UIFilledSprite)obj;
			if (uIFilledSprite != null)
			{
				uIFilledSprite.gameObject.SetActive(value: false);
			}
		}
		IEnumerator enumerator2 = switcherPathsCheckedUI.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is UIFilledSprite))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(UIFilledSprite));
			}
			uIFilledSprite = (UIFilledSprite)obj2;
			if (uIFilledSprite != null)
			{
				uIFilledSprite.gameObject.SetActive(value: false);
			}
		}
	}

	public virtual void enableSwitcherFor(int playerId)
	{
		if (this.playerId == playerId)
		{
			disabled = false;
		}
		if (!Players.isBot(this.playerId) && this.playerId == playerId)
		{
			UIFilledSprite uIFilledSprite = null;
			IEnumerator enumerator = switcherPathsUI.GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is UIFilledSprite))
				{
					obj = RuntimeServices.Coerce(obj, typeof(UIFilledSprite));
				}
				uIFilledSprite = (UIFilledSprite)obj;
				if (uIFilledSprite != null)
				{
					uIFilledSprite.gameObject.SetActive(value: true);
				}
			}
			IEnumerator enumerator2 = switcherPathsCheckedUI.GetEnumerator();
			while (enumerator2.MoveNext())
			{
				object obj2 = enumerator2.Current;
				if (!(obj2 is UIFilledSprite))
				{
					obj2 = RuntimeServices.Coerce(obj2, typeof(UIFilledSprite));
				}
				uIFilledSprite = (UIFilledSprite)obj2;
				if (uIFilledSprite != null)
				{
					uIFilledSprite.gameObject.SetActive(value: true);
				}
			}
		}
		showVisualValues();
	}

	public virtual void switchElement(GameObject @object)
	{
		StorageInt storageInt = ((StorageInt)@object.GetComponent(typeof(StorageInt))) as StorageInt;
		if (storageInt != null)
		{
			switchElement(storageInt.value);
		}
	}

	public virtual void switchElement(int wayIndex)
	{
		if (!disabled && switcherValue != wayIndex)
		{
			NSView.RPC(this as MonoBehaviour, new __PathSwitcher_switchElement_0024callable3_0024536_61__(switchElementRPC).Method, NSTargets.All, wayIndex);
		}
	}

	[RPC]
	public virtual void switchElementRPC(int value)
	{
		switcherValue = value;
		showVisualValues();
	}

	public virtual void changeSwitch()
	{
		if (switcherValue == -1)
		{
			switcherValue = 0;
		}
		else
		{
			switcherValue++;
			if (switcherValue >= switcherPaths.Length)
			{
				switcherValue = 0;
			}
		}
		showVisualValues();
	}

	public virtual void Main()
	{
	}
}
