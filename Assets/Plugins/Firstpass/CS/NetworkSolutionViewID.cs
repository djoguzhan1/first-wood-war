using System;
using UnityEngine;

[Serializable]
public class NetworkSolutionViewID
{
	public int id;

	public NetworkSolutionPlayer player;

	public NetworkSolutionViewID()
	{
	}

	public NetworkSolutionViewID(int id, NetworkSolutionPlayer player)
	{
		this.id = id;
		this.player = player;
	}

	public NetworkSolutionViewID(bool mainThread)
	{
		int viewID = NetworkSolutionMain.AllocateNetworkID();
		onCreate(viewID, mainThread);
	}

	private void onCreate(int viewID, bool mainThread)
	{
		if (!Application.isPlaying)
		{
			player = new NetworkSolutionPlayer(-1);
		}
		else
		{
			player = NetworkSolutionMain.currentPlayer;
		}
		id = viewID;
	}

	public override string ToString()
	{
		return "ID: " + id + "; Player: " + player;
	}
}
