using System;
using MEService;
using UnityEngine;

[Serializable]
public class NS : NetworkSolution
{
	[NonSerialized]
	public static bool[] playersReady = new bool[5];

	[NonSerialized]
	public static float[] playersTime = new float[5];

	[NonSerialized]
	public static bool playersReadyChecked;

	[NonSerialized]
	private static string currentStatus = string.Empty;

	[NonSerialized]
	public static bool hostListReceived;

	[NonSerialized]
	private static int allocatedNumber;

	[NonSerialized]
	private static float nextTimeUpdate;

	public static void setCurrentStatus(string value)
	{
		currentStatus = value;
		Debug.Log(value);
	}

	public static string getCurrentStatus()
	{
		return currentStatus;
	}

	public static void PlayerReady(int playerId, float time)
	{
		playersTime[playerId - 1] = time;
		playersReady[playerId - 1] = true;
	}

	public static void Reset()
	{
		Network.maxConnections = 2;
		playersReadyChecked = false;
		NetworkSolutionView.onlineMode = false;
		for (int i = 0; i < playersReady.Length; i++)
		{
			playersReady[i] = false;
			playersTime[i] = 0f;
		}
	}

	public static void Disconnect()
	{
		Reset();
	}

	public static void Connect()
	{
		Network.Disconnect();
	}

	public static void update()
	{
		if (Service.instance == null || Service.instance.internetState != InternetState.Connected)
		{
			return;
		}
		if (Server.instance != null)
		{
			Server.instance.checkTime();
			Server.instance.checkSales();
			Server.instance.checkOffers();
			Server.instance.checkBullets();
		}
		if (!NetworkSolutionView.onlineMode || playersReadyChecked)
		{
			return;
		}
		for (int i = 0; i < Network.maxConnections; i++)
		{
			if (!playersReady[i])
			{
				return;
			}
		}
		playersReadyChecked = true;
		gameReady();
	}

	public static void checkInternetConnection()
	{
	}

	public static void onHostListReceived()
	{
		hostListReceived = true;
	}

	public static void gameReady()
	{
		Network.maxConnections = 0;
		int i = 0;
		GameObject[] array = ((GameObject[])Resources.FindObjectsOfTypeAll(typeof(GameObject))) as GameObject[];
		for (int length = array.Length; i < length; i++)
		{
			array[i].SendMessage("OnPlayersReady", SendMessageOptions.DontRequireReceiver);
		}
	}

	public static NetworkSolutionViewID allocateViewID()
	{
		return new NetworkSolutionViewID(mainThread: true);
	}

	public static int allocateID(NetworkSolutionView NSView)
	{
		allocatedNumber++;
		return NSView.gameObject.GetInstanceID();
	}
}
