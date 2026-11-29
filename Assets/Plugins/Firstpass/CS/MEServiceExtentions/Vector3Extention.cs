using UnityEngine;
namespace MEServiceExtentions
{
	public static class Vector3Extention
	{
		public static Vector3 Multiply(this Vector3 vector, Vector3 with)
		{
			vector.Scale(with);
			return vector;
		}
	}
}
