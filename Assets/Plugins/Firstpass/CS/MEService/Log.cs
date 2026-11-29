using System;
using UnityEngine;
namespace MEService
{
	public static class Log
	{
		public static bool enabled;

		public static bool exceptionEnabled;

		public static void Write(object value)
		{
			if (enabled)
			{
				Debug.Log("[  LOG  ] " + value);
			}
		}

		public static void Error(object value)
		{
			if (exceptionEnabled)
			{
				throw new Exception("[ ERROR ] CODE: " + value);
			}
		}
	}
}
