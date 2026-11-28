using UnityEngine;

public class NetTest : MonoBehaviourExt
{
	private NetworkSolutionView NSView;

	private void Start()
	{
		NetworkSolutionReference.multiplayerMode = MultiplayerMode.NativeUnity;
		NSView = GetComponent<NetworkSolutionView>();
		NSView.RPC("Test", NSTargets.All, new Vector3(1f, 2f, 3f));
	}

	[RPC]
	public void Test(Vector3 test)
	{
		Debug.Log(test);
	}
}
