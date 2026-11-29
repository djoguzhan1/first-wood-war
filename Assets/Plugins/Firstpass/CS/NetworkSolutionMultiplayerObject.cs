using UnityEngine;

public class NetworkSolutionMultiplayerObject : MonoBehaviourExt
{
	public enum Mode
	{
		Both,
		SingleplayerOnly,
		MultiplayerOnly
	}

	public enum ForPlayer
	{
		All,
		Player1,
		Player2,
		Player3,
		Player4,
		Player5
	}

	public Mode mode;

	public ForPlayer forPlayer;

	public void Awake()
	{
		switch (forPlayer)
		{
		case ForPlayer.Player1:
			if ((!NetworkSolutionView.onlineMode && NetworkSolutionMain.currentPlayer.id != 1) || (NetworkSolutionView.onlineMode && NetworkSolutionMatching.playerSlot != 1))
			{
				Object.DestroyImmediate(base.gameObject);
				return;
			}
			break;
		case ForPlayer.Player2:
			if ((!NetworkSolutionView.onlineMode && NetworkSolutionMain.currentPlayer.id != 2) || (NetworkSolutionView.onlineMode && NetworkSolutionMatching.playerSlot != 2))
			{
				Object.DestroyImmediate(base.gameObject);
				return;
			}
			break;
		case ForPlayer.Player3:
			if ((!NetworkSolutionView.onlineMode && NetworkSolutionMain.currentPlayer.id != 3) || (NetworkSolutionView.onlineMode && NetworkSolutionMatching.playerSlot != 3))
			{
				Object.DestroyImmediate(base.gameObject);
				return;
			}
			break;
		case ForPlayer.Player4:
			if ((!NetworkSolutionView.onlineMode && NetworkSolutionMain.currentPlayer.id != 4) || (NetworkSolutionView.onlineMode && NetworkSolutionMatching.playerSlot != 4))
			{
				Object.DestroyImmediate(base.gameObject);
				return;
			}
			break;
		case ForPlayer.Player5:
			if ((!NetworkSolutionView.onlineMode && NetworkSolutionMain.currentPlayer.id != 5) || (NetworkSolutionView.onlineMode && NetworkSolutionMatching.playerSlot != 5))
			{
				Object.DestroyImmediate(base.gameObject);
				return;
			}
			break;
		}
		switch (mode)
		{
		case Mode.Both:
			break;
		case Mode.SingleplayerOnly:
			if (NetworkSolutionView.onlineMode || NetworkSolutionView.skirmishMode)
			{
				Object.DestroyImmediate(base.gameObject);
			}
			break;
		case Mode.MultiplayerOnly:
			if (!NetworkSolutionView.onlineMode && !NetworkSolutionView.skirmishMode)
			{
				Object.DestroyImmediate(base.gameObject);
			}
			break;
		}
	}
}
