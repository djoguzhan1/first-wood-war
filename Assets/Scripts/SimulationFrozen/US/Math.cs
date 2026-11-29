using System;
using UnityEngine;

[Serializable]
public class Math
{
	public static float pc(float value, float current)
	{
		return value * current / 100f;
	}

	public static float getPercent(float max, float current)
	{
		return current * 100f / max;
	}

	public static bool polyHasPoint(Vector3[] points, Vector3 point)
	{
		float num = 0.001f;
		float num2 = 0f;
		int num3 = 0;
		int result;
		while (true)
		{
			if (num3 < points.Length)
			{
				int num4 = ((num3 == 0) ? (points.Length - 1) : (num3 - 1));
				Vector2 vector = new Vector2(points[num3].x - point.x, points[num3].z - point.z);
				Vector2 vector2 = new Vector2(points[num4].x - point.x, points[num4].z - point.z);
				float num5 = Mathf.Sqrt(vector.x * vector.x + vector.y * vector.y);
				float num6 = Mathf.Sqrt(vector2.x * vector2.x + vector2.y * vector2.y);
				if (num5 < num || !(num6 >= num))
				{
					result = 1;
					break;
				}
				float num7 = vector.x * vector2.y - vector.y * vector2.x;
				float num8 = vector.x * vector2.x + vector.y * vector2.y;
				float f = num8 / num5 / num6;
				float num9 = num7 / num5 / num6;
				float num10 = Mathf.Acos(f) * ((num9 <= 0f) ? (-1f) : 1f);
				num2 += num10;
				num3++;
				continue;
			}
			result = ((num2 * num2 > 1f) ? 1 : 0);
			break;
		}
		return (byte)result != 0;
	}
}
