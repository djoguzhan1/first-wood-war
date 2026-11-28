using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class Misc
{
	[NonSerialized]
	public static Vector3 Vector3Max = new Vector3(3000f, 3000f, 3000f);

	public static float Vector3DistanceXZ(Vector3 v1, Vector3 v2)
	{
		return new Vector2(v2.x - v1.x, v2.z - v1.z).sqrMagnitude;
	}

	public static float Vector3Distance(Vector3 v1, Vector3 v2)
	{
		return new Vector3(v2.x - v1.x, v2.y - v1.y, v2.z - v1.z).sqrMagnitude;
	}

	public static void StartWidgets(GameObject obj)
	{
		int i = 0;
		Component[] componentsInChildren = obj.GetComponentsInChildren(typeof(MonoBehaviour), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((MonoBehaviour)componentsInChildren[i]).enabled = true;
		}
	}

	public static void StopWidgets(GameObject obj)
	{
		int i = 0;
		Component[] componentsInChildren = obj.GetComponentsInChildren(typeof(MonoBehaviour), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((MonoBehaviour)componentsInChildren[i]).enabled = false;
		}
	}

	public static Vector3 randomVector3(Vector3 target, float radius)
	{
		return new Vector3(target.x + UnityEngine.Random.Range(0f - radius, radius), target.y, target.z + UnityEngine.Random.Range(0f - radius, radius));
	}

	public static string formatTime(float time)
	{
		int num = (int)(time / 3600f);
		int num2 = (int)(time / 60f % 60f);
		int num3 = (int)(time % 60f);
		return num.ToString("00") + ":" + num2.ToString("00") + ":" + num3.ToString("00");
	}

	public static string formatDateTime(float time)
	{
		int num = (int)(time / 86400f);
		int num2 = (int)(time / 3600f % 24f);
		int num3 = (int)(time / 60f % 60f);
		int num4 = (int)(time % 60f);
		return num2.ToString("00d") + " " + num2.ToString("00") + ":" + num3.ToString("00") + ":" + num4.ToString("00");
	}

	public static Component FindInParents(Type type, GameObject go)
	{
		object result;
		if (go == null)
		{
			result = null;
		}
		else
		{
			Component component = go.GetComponent(type);
			if (component == null)
			{
				Transform parent = go.transform.parent;
				while (parent != null && component == null)
				{
					component = parent.gameObject.GetComponent(type);
					parent = parent.parent;
				}
			}
			result = component;
		}
		return (Component)result;
	}

	public static void randomizeArray(object[] arr)
	{
		for (int num = arr.Length - 1; num > 0; num--)
		{
			int num2 = UnityEngine.Random.Range(0, num);
			object obj = arr[num];
			arr[num] = arr[num2];
			arr[num2] = obj;
		}
	}

	public static Vector3 getColliderSize(Transform target, MiscColliderSize sizeType)
	{
		Vector3 result = Vector3.zero;
		Collider collider = target.collider;
		if (!collider)
		{
			collider = ((BoxCollider)target.GetComponent(typeof(BoxCollider))) as BoxCollider;
		}
		if ((bool)collider)
		{
			result = collider.bounds.size;
			if (sizeType == MiscColliderSize.XOnly)
			{
				result.y = 0f;
				result.z = 0f;
			}
			if (sizeType == MiscColliderSize.YOnly)
			{
				result.x = 0f;
				result.z = 0f;
			}
			if (sizeType == MiscColliderSize.ZOnly)
			{
				result.x = 0f;
				result.y = 0f;
			}
		}
		return result;
	}

	public static void setLayers(GameObject obj, LayerMask layer)
	{
		obj.layer = layer;
		IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(obj.transform);
		while (enumerator.MoveNext())
		{
			object obj2 = enumerator.Current;
			if (!(obj2 is Transform))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(Transform));
			}
			Transform transform = (Transform)obj2;
			setLayers(transform.gameObject, layer);
			UnityRuntimeServices.Update(enumerator, transform);
		}
	}

	public static Vector3 vectorsMultiply(Vector3 v1, Vector3 v2)
	{
		return new Vector3(v1.x * v2.x, v1.y * v2.y, v1.z * v2.z);
	}

	public static bool positionIn(Vector2 coor, Vector4 coors)
	{
		return (!(coor.x <= coors.x) && !(coor.y <= coors.y) && !(coor.x >= coors.x + coors.z) && !(coor.y >= coors.y + coors.w)) ? true : false;
	}

	public static Vector3[] addVectorItem(Vector3[] source, Vector3 item)
	{
		Vector3[] array = new Vector3[source.Length + 1];
		array[array.Length - 1] = item;
		for (int i = 0; i < source.Length; i++)
		{
			ref Vector3 reference = ref array[i];
			reference = source[i];
		}
		return array;
	}

	public static bool touchIsLeftSide(Vector2 vec)
	{
		return !(vec.x >= (float)(Screen.width / 3));
	}

	public static bool touchIsRightSide(Vector2 vec)
	{
		return !(vec.x <= (float)(Screen.width / 3 * 2));
	}

	public static bool touchIsTop(Vector2 vec)
	{
		Vector2 vector = new Vector2(Screen.width / 2, Screen.height / 2);
		Vector2 b = vector + new Vector2(0f, -5f);
		Vector2 b2 = vector + new Vector2(0f, 5f);
		Vector2 b3 = vector + new Vector2(5f, 0f);
		Vector2 b4 = vector + new Vector2(-5f, 0f);
		float num = Vector2.Distance(vec, b);
		float b5 = Vector2.Distance(vec, b2);
		float b6 = Vector2.Distance(vec, b3);
		float b7 = Vector2.Distance(vec, b4);
		return (Mathf.Min(num, b5) == num && Mathf.Min(num, b6) == num && Mathf.Min(num, b7) == num) ? true : false;
	}

	public static bool touchIsBottom(Vector2 vec)
	{
		Vector2 vector = new Vector2(Screen.width / 2, Screen.height / 2);
		Vector2 b = vector + new Vector2(0f, -5f);
		Vector2 b2 = vector + new Vector2(0f, 5f);
		Vector2 b3 = vector + new Vector2(5f, 0f);
		Vector2 b4 = vector + new Vector2(-5f, 0f);
		float b5 = Vector2.Distance(vec, b);
		float num = Vector2.Distance(vec, b2);
		float b6 = Vector2.Distance(vec, b3);
		float b7 = Vector2.Distance(vec, b4);
		return (Mathf.Min(num, b5) == num && Mathf.Min(num, b6) == num && Mathf.Min(num, b7) == num) ? true : false;
	}

	public static bool touchIsRight(Vector2 vec)
	{
		Vector2 vector = new Vector2(Screen.width / 2, Screen.height / 2);
		Vector2 b = vector + new Vector2(0f, -5f);
		Vector2 b2 = vector + new Vector2(0f, 5f);
		Vector2 b3 = vector + new Vector2(5f, 0f);
		Vector2 b4 = vector + new Vector2(-5f, 0f);
		float b5 = Vector2.Distance(vec, b);
		float b6 = Vector2.Distance(vec, b2);
		float num = Vector2.Distance(vec, b3);
		float b7 = Vector2.Distance(vec, b4);
		return (Mathf.Min(num, b6) == num && Mathf.Min(num, b5) == num && Mathf.Min(num, b7) == num) ? true : false;
	}

	public static bool touchIsLeft(Vector2 vec)
	{
		Vector2 vector = new Vector2(Screen.width / 2, Screen.height / 2);
		Vector2 b = vector + new Vector2(0f, -5f);
		Vector2 b2 = vector + new Vector2(0f, 5f);
		Vector2 b3 = vector + new Vector2(5f, 0f);
		Vector2 b4 = vector + new Vector2(-5f, 0f);
		float b5 = Vector2.Distance(vec, b);
		float b6 = Vector2.Distance(vec, b2);
		float b7 = Vector2.Distance(vec, b3);
		float num = Vector2.Distance(vec, b4);
		return (Mathf.Min(num, b6) == num && Mathf.Min(num, b7) == num && Mathf.Min(num, b5) == num) ? true : false;
	}
}
