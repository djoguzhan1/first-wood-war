using UnityEngine;

public static class ObjectCache
{
	public static void Reset()
	{
	}

	public static void setCache(string key, string obj)
	{
	}

	public static void setCache(string key, Object obj)
	{
	}

	public static void setCache(string key, Object[] objs)
	{
	}

	public static void setCacheAll(string key)
	{
	}

	public static Object getCache(string key)
	{
		return Resources.Load(key);
	}
}
