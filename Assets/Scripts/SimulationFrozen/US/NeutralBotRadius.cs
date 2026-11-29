using System;
using System.Collections;
using System.Collections.Generic;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
[AddComponentMenu("Bots/Radius")]
public class NeutralBotRadius : NeutralBot
{
	public StorageUnit unit;

	public bool multi;

	public StorageUnit[] units;

	public Transform startPoint;

	public bool generate;

	public float generateMaxDistance;

	public float radius;

	public string setUnitTag;

	public bool destroyAllOnCondition;

	private Transform[] points;

	private List<UnitMain> currentUnits;

	public NeutralBotRadius()
	{
		generate = true;
		generateMaxDistance = 2f;
		radius = 10f;
		setUnitTag = string.Empty;
		currentUnits = new List<UnitMain>();
	}

	public override void OnRefresh()
	{
		if (!generate)
		{
			return;
		}
		PathPoint pathPoint = null;
		if (!pp || !(group != string.Empty))
		{
			return;
		}
		int num = 0;
		Transform transform = pp.insPointsContainer.transform.Find("Neutral");
		if (transform != null)
		{
			IEnumerator enumerator = transform.GetComponentsInChildren(typeof(PathPoint)).GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is PathPoint))
				{
					obj = RuntimeServices.Coerce(obj, typeof(PathPoint));
				}
				pathPoint = (PathPoint)obj;
				if (pathPoint.group == group)
				{
					pathPoint.setUnitTag = setUnitTag;
					num++;
				}
			}
			points = new Transform[num];
			num = 0;
			IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(PathPoint)).GetEnumerator();
			while (enumerator2.MoveNext())
			{
				object obj2 = enumerator2.Current;
				if (!(obj2 is PathPoint))
				{
					obj2 = RuntimeServices.Coerce(obj2, typeof(PathPoint));
				}
				pathPoint = (PathPoint)obj2;
				if (pathPoint.group == group)
				{
					points[num] = pathPoint.transform;
					num++;
				}
			}
		}
		if (!(startPoint == null) || !(transform != null))
		{
			return;
		}
		IEnumerator enumerator3 = transform.GetComponentsInChildren(typeof(PathPoint)).GetEnumerator();
		while (enumerator3.MoveNext())
		{
			object obj3 = enumerator3.Current;
			if (!(obj3 is PathPoint))
			{
				obj3 = RuntimeServices.Coerce(obj3, typeof(PathPoint));
			}
			pathPoint = (PathPoint)obj3;
			if (pathPoint.group == group)
			{
				startPoint = pathPoint.transform;
				break;
			}
		}
	}

	public override void OnInit()
	{
		if (!generate)
		{
			return;
		}
		int num = 0;
		if (!pp || !(group != string.Empty))
		{
			return;
		}
		float num2 = generateMaxDistance;
		int num3 = 0;
		float num4 = 0f;
		PathPoint pathPoint = null;
		Transform transform = pp.insPointsContainer.transform.Find("Neutral");
		if (transform != null)
		{
			IEnumerator enumerator = transform.GetComponentsInChildren(typeof(PathPoint)).GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is PathPoint))
				{
					obj = RuntimeServices.Coerce(obj, typeof(PathPoint));
				}
				pathPoint = (PathPoint)obj;
				if (pathPoint.group == group)
				{
					UnityEngine.Object.DestroyImmediate(pathPoint.gameObject);
				}
			}
		}
		for (num = 0; num < pp.prevPoints.Count; num++)
		{
			num4 = Vector3.Distance(pp.prevPoints[num].transform.position, tr.position);
			if (!(num4 > radius))
			{
				pathPoint = pp.prevPoints[num] as PathPoint;
				if (!pathPoint.neutral)
				{
					num3++;
				}
			}
		}
		points = new Transform[num3];
		num3 = 0;
		for (num = 0; num < pp.prevPoints.Count; num++)
		{
			num4 = Vector3.Distance(pp.prevPoints[num].transform.position, tr.position);
			if (!(num4 > radius))
			{
				pathPoint = pp.prevPoints[num] as PathPoint;
				if (!pathPoint.neutral)
				{
					points[num3] = pp.prevPoints[num].transform;
					pp.placePoint(points[num3].position + new Vector3(UnityEngine.Random.Range(0f - num2, num2), 0f, UnityEngine.Random.Range(0f - num2, num2)), group);
					pp.placePoint(points[num3].position - new Vector3(UnityEngine.Random.Range(0f - num2, num2), 0f, UnityEngine.Random.Range(0f - num2, num2)), group);
					num3++;
				}
			}
		}
		num3 = 0;
		transform = pp.insPointsContainer.transform.Find("Neutral");
		if (!(transform != null))
		{
			return;
		}
		IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(PathPoint)).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is PathPoint))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(PathPoint));
			}
			pathPoint = (PathPoint)obj2;
			if (pathPoint.group == group)
			{
				if (num3 == 0)
				{
					startPoint = pathPoint.transform;
				}
				num3++;
			}
		}
	}

	public override void OnCondition()
	{
		if (playerMain != null)
		{
			if (destroyAllOnCondition)
			{
				destroyCurrentGroup();
			}
			else
			{
				prepareUnits();
			}
		}
	}

	private void prepareUnits()
	{
		currentUnits = new List<UnitMain>();
		if (multi)
		{
			int i = 0;
			StorageUnit[] array = units;
			for (int length = array.Length; i < length; i++)
			{
				createUnit(startPoint, array[i]);
			}
		}
		else
		{
			createUnit(startPoint, unit);
		}
	}

	public virtual void createUnit(Transform startPoint, StorageUnit unit)
	{
		if (App.playerId == 1)
		{
			buildUnit(GlobalUnitList.convertToUID(unit.branch, unit.level), startPoint);
		}
	}

	private void buildUnit(string unitUID, Transform startPoint)
	{
		NSView.RPC(this as MonoBehaviour, new __NeutralBotRadius_buildUnit_0024callable21_0024229_61__(buildUnitRPC).Method, NSTargets.All, NS.allocateViewID(), unitUID);
	}

	public virtual void destroyCurrentGroup()
	{
		NSView.RPC(this as MonoBehaviour, new __VillageMain_upgradeVillage_0024callable8_0024755_69__(destroyCurrentGroupRPC).Method, NSTargets.All);
	}

	[RPC]
	public virtual void destroyCurrentGroupRPC()
	{
		if (!RuntimeServices.EqualityOperator(currentUnits, null) && currentUnits.Count > 0)
		{
			IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(currentUnits);
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is UnitMain))
				{
					obj = RuntimeServices.Coerce(obj, typeof(UnitMain));
				}
				UnitMain unitMain = (UnitMain)obj;
				if (unitMain != null)
				{
					unitMain.destroy();
					UnityRuntimeServices.Update(enumerator, unitMain);
				}
			}
		}
		if (NetworkSolutionMain.isMe(neutralId))
		{
			prepareUnits();
		}
	}

	[RPC]
	public virtual void buildUnitRPC(NetworkSolutionViewID viewID, string unitUID)
	{
		BuildingUnit buildingUnit = GlobalUnitList.getUnit(unitUID);
		if (buildingUnit != null && buildingUnit.cost != null)
		{
			BuildingUnit buildingUnit2 = new BuildingUnit(buildingUnit);
			buildingUnit2.cost = buildingUnit.cost;
			buildingUnit2.cost.start();
			buildUnit(viewID, buildingUnit2);
		}
	}

	private void buildUnit(NetworkSolutionViewID viewID, BuildingUnit buildingUnit)
	{
		if (startPoint != null)
		{
			UnitCreator.createUnit(viewID, startPoint, neutralId, buildingUnit);
		}
	}

	public override void DrawGizmos()
	{
		init();
		if (!(tr == null))
		{
			Gizmos.color = Color.red;
			float a = 0.5f;
			Color color = Gizmos.color;
			float num = (color.a = a);
			Color color2 = (Gizmos.color = color);
			Gizmos.DrawSphere(tr.position, 3f);
			if (generate)
			{
				Gizmos.color = Color.green;
				float a2 = 0.1f;
				Color color4 = Gizmos.color;
				float num2 = (color4.a = a2);
				Color color5 = (Gizmos.color = color4);
				Gizmos.DrawSphere(tr.position, radius);
			}
		}
	}

	public virtual void Main()
	{
	}
}
