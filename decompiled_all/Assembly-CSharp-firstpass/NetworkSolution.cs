using UnityEngine;

public class NetworkSolution : MonoBehaviourExt
{
	private NetworkSolutionView _NSView;

	public NetworkSolutionView NSView
	{
		get
		{
			if (_NSView == null)
			{
				_NSView = GetComponent<NetworkSolutionView>();
			}
			return _NSView;
		}
		set
		{
			_NSView = value;
		}
	}

	public static bool isClient()
	{
		if (NetworkSolutionReference.multiplayerMode == MultiplayerMode.GameCenter)
		{
			return NetworkSolutionMatching.playerSlot == 2;
		}
		return Network.isClient;
	}

	public static bool isServer()
	{
		if (NetworkSolutionReference.multiplayerMode == MultiplayerMode.GameCenter)
		{
			return NetworkSolutionMatching.playerSlot == 1;
		}
		return Network.isServer;
	}

	public static bool CreateOrJoin(int level)
	{
		if (!JoinGame(level))
		{
			CreateGame(level);
		}
		return Network.isServer;
	}

	public static bool CreateGame(int level)
	{
		return false;
	}

	public static bool JoinGame(int level)
	{
		return false;
	}
}
