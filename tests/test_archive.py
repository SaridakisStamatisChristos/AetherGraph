import zipfile
import pytest
from aethergraph.archive import validate_project,write_archive,restore_archive,migrate_copy
from aethergraph.examples import catalog
from aethergraph.io import Project
from aethergraph.sdk import MethodRequest,run_algorithm
from aethergraph.errors import GraphError

def test_archive_and_copy(tmp_path):
    g,m,o=catalog()["shortest-paths"];p=Project.create(tmp_path/"p",g);p.record(run_algorithm(g,MethodRequest(m,o)))
    expected=validate_project(p)
    assert migrate_copy(p,tmp_path/"copy")==expected
    z=write_archive(p,tmp_path/"good.zip")
    assert restore_archive(z,tmp_path/"restored")==expected
    with zipfile.ZipFile(tmp_path/"bad.zip","w") as archive:archive.writestr("../escape","bad")
    with pytest.raises(GraphError):restore_archive(tmp_path/"bad.zip",tmp_path/"rejected")
    assert not (tmp_path/"rejected").exists()
