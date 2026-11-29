using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class TestUnitRun : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024Start_00241679 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal TestUnitRun _0024self__00241680;

			public _0024(TestUnitRun self_)
			{
				_0024self__00241680 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (!Application.isPlaying)
					{
						goto case 1;
					}
					instance = _0024self__00241680;
					Application.LoadLevelAdditive("config");
					goto case 2;
				case 2:
					if (!GlobalUnitList.isConfig())
					{
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					GlobalUnitList.generateList(UnitDataBranchType.Unit);
					GlobalUnitList.generateList(UnitDataBranchType.Tower);
					App.initialize();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal TestUnitRun _0024self__00241681;

		public _0024Start_00241679(TestUnitRun self_)
		{
			_0024self__00241681 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241681);
		}
	}

	[HideInInspector]
	public int branch;

	[HideInInspector]
	public int level;

	[HideInInspector]
	public Transform spawnPoint;

	public Transform[] spawnPoint1;

	public Transform[] spawnPoint2;

	[HideInInspector]
	public int playerId;

	[HideInInspector]
	public System.Collections.Generic.List<TestUnitRunItem> units;

	private int selectedIndex;

	public BuildingUnit selectedUnitInfo;

	[NonSerialized]
	public static TestUnitRun instance;

	private int selGridPlayerInt;

	private int selGridUnitInt;

	public TestUnitRun()
	{
		playerId = 1;
		selectedIndex = -1;
	}

	public virtual void OnEnable()
	{
		int[] array = new int[6] { 0, 3, 6, 9, 12, 15 };
		units = new System.Collections.Generic.List<TestUnitRunItem>();
		TestUnitRunItem testUnitRunItem = null;
		TestUnitRunItem testUnitRunItem2 = null;
		for (int i = 0; i < array.Length; i++)
		{
			int num = 0;
			for (num = 0; num < 9; num++)
			{
				testUnitRunItem = new TestUnitRunItem();
				int index = num;
				int num2 = 0;
				if (num > 5)
				{
					if (num == 6)
					{
						for (int j = 0; j < 3; j++)
						{
							testUnitRunItem2 = new TestUnitRunItem();
							testUnitRunItem2.branch = -1;
							testUnitRunItem2.index = -1;
							units.Add(testUnitRunItem2);
						}
					}
					num2 = 1;
					index = num - 3;
				}
				testUnitRunItem.branch = array[i] + num2;
				testUnitRunItem.index = index;
				units.Add(testUnitRunItem);
			}
		}
	}

	private void drawSeparator()
	{
	}

	public virtual void OnGUI()
	{
		if (Application.platform == RuntimePlatform.WindowsWebPlayer)
		{
			GUIDraw(new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(drawSeparator)));
		}
	}

	public virtual void GUIDraw(ICallable sepFunc)
	{
		sepFunc.Call(new object[0]);
		GUI.color = Color.red;
		if (GUILayout.Button("KILL ALL", GUILayout.Height(50f)))
		{
			killAll();
		}
		sepFunc.Call(new object[0]);
		GUI.color = Color.green;
		if (GUILayout.Button("SPAWN", GUILayout.Height(50f)))
		{
			bool flag = false;
			if (playerId == 0)
			{
				flag = true;
			}
			branch = units[selGridUnitInt].branch;
			level = units[selGridUnitInt].index;
			if (flag)
			{
				playerId = 1;
				spawnPoint = spawnPoint1[UnityEngine.Random.Range(0, spawnPoint1.Length)];
				spawnUnit();
				playerId = 2;
				spawnPoint = spawnPoint2[UnityEngine.Random.Range(0, spawnPoint2.Length)];
				spawnUnit();
			}
			else
			{
				if (playerId == 1)
				{
					spawnPoint = spawnPoint1[UnityEngine.Random.Range(0, spawnPoint1.Length)];
				}
				if (playerId == 2)
				{
					spawnPoint = spawnPoint2[UnityEngine.Random.Range(0, spawnPoint2.Length)];
				}
				spawnUnit();
			}
			if (flag)
			{
				playerId = 0;
			}
		}
		sepFunc.Call(new object[0]);
		GUI.color = Color.cyan;
		selGridPlayerInt = GUILayout.SelectionGrid(selGridPlayerInt, new string[3] { "Both", "Player 1 only", "Player 2 only" }, 3, GUILayout.Height(50f));
		playerId = selGridPlayerInt;
		sepFunc.Call(new object[0]);
		GUI.color = Color.white;
		int index = GUILayout.SelectionGrid(selGridUnitInt, convertToArrString(units.ToArray()), 6, GUILayout.Height(500f));
		if (units[index].branch != -1)
		{
			selGridUnitInt = index;
		}
		sepFunc.Call(new object[0]);
		if (Application.isPlaying)
		{
			updateUnitInfo(selGridUnitInt);
			sepFunc.Call(new object[0]);
		}
	}

	public virtual IEnumerator Start()
	{
		return new _0024Start_00241679(this).GetEnumerator();
	}

	private string[] convertToArrString(TestUnitRunItem[] arr)
	{
		string[] array = new string[arr.Length];
		int num = 0;
		int i = 0;
		for (int length = arr.Length; i < length; i++)
		{
			array[num] = arr[i].ToString();
			num++;
		}
		return array;
	}

	public virtual void updateUnitInfo(int selectedIndex)
	{
		if (this.selectedIndex != selectedIndex)
		{
			this.selectedIndex = selectedIndex;
			selectedUnitInfo = GlobalUnitList.getUnit(units[selectedIndex].branch, units[selectedIndex].index);
		}
	}

	public virtual void killAll()
	{
		if (Application.isPlaying)
		{
		}
	}

	public virtual void spawnUnit()
	{
		if (Application.isPlaying)
		{
			string uniqueId = GlobalUnitList.getUnitItemData(branch, level).getUniqueId();
			for (int i = 0; i < 10; i++)
			{
				buildUnitRPC(NS.allocateViewID(), uniqueId, 0, spawnPoint.position, playerId);
			}
		}
	}

	public virtual void unitCast(Transform tr, StorageUnit unitInfo, int pid)
	{
		buildUnitRPC(NS.allocateViewID(), GlobalUnitList.convertToUID(unitInfo.branch, unitInfo.level), 0, tr.position, pid);
	}

	public virtual void buildUnitRPC(NetworkSolutionViewID viewID, string unitUID, int roadId, Vector3 pos, int pid)
	{
		BuildingUnit unit = GlobalUnitList.getUnit(unitUID);
		if (unit != null && unit.cost != null)
		{
			BuildingUnit buildingUnit = new BuildingUnit(unit);
			buildingUnit.cost = unit.cost;
			buildingUnit.cost.start();
			buildUnit(viewID, buildingUnit, Vector3.zero, roadId, pos, pid);
		}
	}

	private void buildUnit(NetworkSolutionViewID viewID, BuildingUnit buildingUnit, Vector3 offset, int roadId, Vector3 pos, int pid)
	{
		UnitCreator.createUnit(viewID, pos, offset, roadId, pid, buildingUnit, NS.allocateViewID());
	}

	public virtual void OnDrawGizmos()
	{
		if (spawnPoint1 != null)
		{
			Gizmos.color = Color.red;
			int i = 0;
			Transform[] array = spawnPoint1;
			for (int length = array.Length; i < length; i++)
			{
				Gizmos.DrawSphere(array[i].position, 2f);
			}
		}
		if (spawnPoint2 != null)
		{
			Gizmos.color = Color.blue;
			int j = 0;
			Transform[] array2 = spawnPoint2;
			for (int length2 = array2.Length; j < length2; j++)
			{
				Gizmos.DrawSphere(array2[j].position, 2f);
			}
		}
	}

	public virtual void Main()
	{
	}
}
