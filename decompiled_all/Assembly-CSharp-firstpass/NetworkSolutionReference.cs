using UnityEngine;

public class NetworkSolutionReference : MonoBehaviourExt
{
	public static MultiplayerMode multiplayerMode = MultiplayerMode.GameCenter;

	public static RPCMode convertTargetToOthers(NSTargets target)
	{
		return target switch
		{
			NSTargets.All => RPCMode.Others, 
			NSTargets.Others => RPCMode.Others, 
			NSTargets.AllBuffered => RPCMode.OthersBuffered, 
			NSTargets.OthersBuffered => RPCMode.OthersBuffered, 
			_ => RPCMode.Others, 
		};
	}

	public static RPCMode convertTarget(NSTargets target)
	{
		return target switch
		{
			NSTargets.All => RPCMode.All, 
			NSTargets.Others => RPCMode.Others, 
			NSTargets.AllBuffered => RPCMode.AllBuffered, 
			NSTargets.OthersBuffered => RPCMode.OthersBuffered, 
			_ => RPCMode.All, 
		};
	}

	public static int convertTargetToInt(NSTargets target)
	{
		return target switch
		{
			NSTargets.All => 0, 
			NSTargets.Others => 1, 
			NSTargets.AllBuffered => 2, 
			NSTargets.OthersBuffered => 3, 
			_ => 0, 
		};
	}

	public static NSTargets convertTargetFromInt(int target)
	{
		return target switch
		{
			0 => NSTargets.All, 
			1 => NSTargets.Others, 
			2 => NSTargets.AllBuffered, 
			3 => NSTargets.OthersBuffered, 
			_ => NSTargets.All, 
		};
	}
}
