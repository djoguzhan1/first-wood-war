using UnityEngine;

public class EventRecieverTest : MonoBehaviour
{
	private string LoginLabel = "No Log Yet";

	private string PostLabel = "No Post Yet";

	public void OnEnable()
	{
		VkReciever.VkLoginOk += VkLoginOk;
		VkReciever.VkLoginFailed += VkLoginFailed;
		VkReciever.VkPostOk += VkPostOk;
		VkReciever.VkPostFailed += VkPostFailed;
	}

	public void OnDisable()
	{
		VkReciever.VkLoginOk -= VkLoginOk;
		VkReciever.VkLoginFailed -= VkLoginFailed;
		VkReciever.VkPostOk -= VkPostOk;
		VkReciever.VkPostFailed -= VkPostFailed;
	}

	private void VkLoginOk()
	{
		LoginLabel = "LoginOk";
	}

	private void VkLoginFailed()
	{
		LoginLabel = "LoginFailed";
	}

	private void VkPostOk()
	{
		PostLabel = "PostOk";
	}

	private void VkPostFailed()
	{
		PostLabel = "PostFailed";
	}

	private void OnGUI()
	{
		GUI.Box(new Rect(500f, 10f, 200f, 100f), LoginLabel);
		GUI.Box(new Rect(500f, 400f, 200f, 100f), PostLabel);
	}
}
